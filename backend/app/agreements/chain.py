from datetime import UTC, datetime
from functools import wraps
from threading import Lock

import httpx
from eth_abi import decode, encode
from eth_hash.auto import keccak
from sqlalchemy import select

from app.agreements.manifest import ZERO
from app.agreements.models import AgreementCandidate
from app.core.errors import APIError

ACTIVATE_SIGNATURE = (
    "activate((bytes32,uint256,bytes32,bytes32,bytes32,bytes32,uint256),"
    "address,address[],address,bytes[])"
)
ACTIVATION_EVENT = (
    "0x" + keccak(b"AgreementActivated(bytes32,uint256,bytes32,bytes32,bytes32)").hex()
)


def verified_response(function):
    """Malformed/unavailable public RPC data never becomes a confirmed application fact."""

    @wraps(function)
    def wrapped(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except APIError:
            raise
        except (ValueError, KeyError, TypeError, AttributeError, OverflowError, IndexError):
            raise APIError(
                503, "INVALID_CHAIN_RESPONSE", "The chain response could not be verified."
            ) from None

    return wrapped


def selector(signature: str) -> str:
    return "0x" + keccak(signature.encode())[:4].hex()


def activation_data(
    typed: dict, client: str, contributors: list[str], resolver: str, signatures: list[str]
) -> str:
    message = typed["message"]
    agreement = [
        bytes.fromhex(message["projectId"][2:]),
        int(message["version"]),
        bytes.fromhex(message["prevHash"][2:]),
        bytes.fromhex(message["manifestHash"][2:]),
        bytes.fromhex(message["termsRoot"][2:]),
        bytes.fromhex(message["partiesHash"][2:]),
        int(message["signDeadline"]),
    ]
    data = encode(
        [
            "(bytes32,uint256,bytes32,bytes32,bytes32,bytes32,uint256)",
            "address",
            "address[]",
            "address",
            "bytes[]",
        ],
        [agreement, client, contributors, resolver, [bytes.fromhex(s[2:]) for s in signatures]],
    )
    return selector(ACTIVATE_SIGNATURE) + data.hex()


class RegistryRPC:
    """Read-only RPC adapter; user wallets hold signing authority."""

    def __init__(self, settings):
        self.settings = settings
        self._client = None
        self._client_lock = Lock()

    def close(self):
        if self._client is not None:
            self._client.close()

    def funded_snapshot(self, project):
        from app.settlement.chain import funded_snapshot

        return funded_snapshot(self, project)

    def rpc(self, method: str, params: list):
        if method not in {
            "eth_chainId",
            "eth_getBlockByNumber",
            "eth_getCode",
            "eth_call",
            "eth_estimateGas",
            "eth_getTransactionReceipt",
            "eth_getTransactionByHash",
            "eth_getLogs",
        }:
            raise APIError(
                500, "RPC_METHOD_FORBIDDEN", "This adapter permits read-only methods only."
            )
        try:
            with self._client_lock:
                if self._client is None:
                    self._client = httpx.Client(timeout=5, follow_redirects=False)
            response = self._client.post(
                self.settings.rpc_url,
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": method,
                    "params": params,
                },
            )
            response.raise_for_status()
            body = response.json()
            if "error" in body:
                if method in {"eth_call", "eth_estimateGas"}:
                    raise APIError(
                        409, "CHAIN_REJECTED", "The configured contract rejected the operation."
                    )
                raise ValueError("RPC error")
            return body["result"]
        except APIError:
            raise
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            raise APIError(
                503, "RPC_UNAVAILABLE", "The chain could not be verified; retry later."
            ) from None

    @verified_response
    def head(self) -> dict:
        if int(self.rpc("eth_chainId", []), 16) != self.settings.chain_id:
            raise APIError(503, "WRONG_RPC_CHAIN", "The RPC returned an unexpected chain.")
        block = self.rpc("eth_getBlockByNumber", ["latest", False])
        if not block:
            raise APIError(503, "RPC_UNAVAILABLE", "The latest block is unavailable.")
        age = datetime.now(UTC).timestamp() - int(block["timestamp"], 16)
        if not -30 <= age <= self.settings.rpc_max_age_seconds:
            raise APIError(503, "RPC_STALE", "The latest chain block is not fresh.")
        return block

    def require_eoa(self, address: str) -> None:
        self.head()
        if self.rpc("eth_getCode", [address, "latest"]) != "0x":
            raise APIError(
                422, "EOA_REQUIRED", "Contract/delegated wallets are unsupported in this MVP."
            )

    @verified_response
    def _contract(self, project, tag: str) -> str:
        if project.chain_id != self.settings.chain_id:
            raise APIError(503, "WRONG_RPC_CHAIN", "The project uses a different chain.")
        if not project.registry_address or not project.registry_code_hash:
            raise APIError(
                503, "REGISTRY_NOT_CONFIGURED", "A verified registry deployment is required."
            )
        code = self.rpc("eth_getCode", [project.registry_address, tag])
        if (
            not code
            or code == "0x"
            or "0x" + keccak(bytes.fromhex(code[2:])).hex() != project.registry_code_hash
        ):
            raise APIError(
                503, "REGISTRY_CODE_MISMATCH", "The configured registry code cannot be verified."
            )
        return project.registry_address

    def call(
        self,
        address: str,
        signature: str,
        types: list[str],
        values: list,
        outputs: list[str],
        tag: str = "latest",
    ):
        data = selector(signature) + encode(types, values).hex()
        value = self.rpc("eth_call", [{"to": address, "data": data}, tag])
        try:
            return decode(outputs, bytes.fromhex(value[2:]))
        except Exception:
            raise APIError(
                503, "INVALID_CHAIN_RESPONSE", "The contract response could not be decoded."
            ) from None

    @verified_response
    def snapshot(self, project, confirmed: bool = False, at_block: int | None = None) -> dict:
        head = self.head()
        number = int(head["number"], 16)
        target = max(0, number - self.settings.confirmations + 1) if confirmed else number
        if at_block is not None:
            if not 0 <= at_block <= target:
                raise APIError(503, "INVALID_SNAPSHOT_BLOCK", "Snapshot block is not confirmed.")
            target = at_block
        tag = hex(target)
        address = self._contract(project, tag)
        if not project.chain_project_id:
            return {
                "version": 0,
                "manifestHash": ZERO,
                "termsRoot": ZERO,
                "timestamp": int(head["timestamp"], 16),
                "blockNumber": target,
                "client": None,
                "contributors": [],
                "resolver": None,
            }
        identifier = bytes.fromhex(project.chain_project_id[2:])
        (version,) = self.call(
            address, "activeVersion(bytes32)", ["bytes32"], [identifier], ["uint256"], tag
        )
        previous, root = self.call(
            address,
            "getVersion(bytes32,uint256)",
            ["bytes32", "uint256"],
            [identifier, version],
            ["bytes32", "bytes32"],
            tag,
        )
        client, contributors, resolver = self.call(
            address,
            "getParties(bytes32)",
            ["bytes32"],
            [identifier],
            ["address", "address[]", "address"],
            tag,
        )
        return {
            "version": version,
            "manifestHash": "0x" + previous.hex(),
            "termsRoot": "0x" + root.hex(),
            "timestamp": int(head["timestamp"], 16),
            "blockNumber": target,
            "client": client.lower(),
            "contributors": [c.lower() for c in contributors],
            "resolver": resolver.lower(),
        }

    def validate_token(self, project) -> None:
        if not project.token_address or not project.escrow_address:
            raise APIError(
                503, "DEPLOYMENT_INCOMPLETE", "Token and escrow targets must be configured."
            )
        self.head()
        if self.rpc("eth_getCode", [project.escrow_address, "latest"]) == "0x":
            raise APIError(503, "ESCROW_NOT_DEPLOYED", "The configured escrow target has no code.")
        code = self.rpc("eth_getCode", [project.token_address, "latest"])
        if not code or code == "0x":
            raise APIError(503, "TOKEN_NOT_DEPLOYED", "The configured token has no deployed code.")
        (decimals,) = self.call(project.token_address, "decimals()", [], [], ["uint8"])
        if decimals != 6:
            raise APIError(503, "TOKEN_DECIMALS_MISMATCH", "The token must use 6 decimal places.")

    @verified_response
    def simulate(self, project, data: str, sender: str) -> str:
        self.head()
        self._contract(project, "latest")
        transaction = {"from": sender, "to": project.registry_address, "data": data, "value": "0x0"}
        self.rpc("eth_call", [transaction, "latest"])
        return str(int(self.rpc("eth_estimateGas", [transaction]), 16))

    @verified_response
    def confirmation(self, project, candidate, tx_hash: str) -> dict | None:
        head = self.head()
        self._contract(project, "latest")
        receipt = self.rpc("eth_getTransactionReceipt", [tx_hash])
        if receipt is None:
            return None
        if (
            receipt.get("transactionHash", "").lower() != tx_hash
            or receipt.get("to", "").lower() != project.registry_address
            or receipt.get("status") != "0x1"
        ):
            raise APIError(
                409, "INVALID_ACTIVATION_RECEIPT", "This is not a successful registry activation."
            )
        block_number = int(receipt["blockNumber"], 16)
        canonical = self.rpc("eth_getBlockByNumber", [hex(block_number), False])
        if not canonical or canonical["hash"] != receipt["blockHash"]:
            raise APIError(409, "CHAIN_REORG", "The activation block is no longer canonical.")
        if int(head["number"], 16) - block_number + 1 < self.settings.confirmations:
            return None
        tx = self.rpc("eth_getTransactionByHash", [tx_hash])
        if (
            not tx
            or tx.get("hash", "").lower() != tx_hash
            or tx.get("to", "").lower() != project.registry_address
            or not tx.get("input", "").startswith(selector(ACTIVATE_SIGNATURE))
        ):
            raise APIError(
                409, "INVALID_ACTIVATION_RECEIPT", "The transaction does not activate an agreement."
            )
        topics = [
            ACTIVATION_EVENT,
            project.chain_project_id,
            "0x" + int(candidate.version).to_bytes(32, "big").hex(),
        ]
        expected = [candidate.manifest_hash, candidate.terms_root, candidate.parties_hash]
        matching = False
        for log in receipt.get("logs", []):
            if (
                log.get("address", "").lower() != project.registry_address
                or log.get("topics") != topics
                or log.get("removed", False)
            ):
                continue
            try:
                decoded = decode(["bytes32"] * 3, bytes.fromhex(log["data"][2:]))
                matching |= ["0x" + value.hex() for value in decoded] == expected
            except Exception:
                pass
        if not matching:
            raise APIError(
                409,
                "ACTIVATION_EVENT_MISMATCH",
                "The receipt does not match the frozen commitment.",
            )
        snapshot = self.snapshot(project, confirmed=True)
        hashes = self.call(
            project.registry_address,
            "getVersion(bytes32,uint256)",
            ["bytes32", "uint256"],
            [bytes.fromhex(project.chain_project_id[2:]), int(candidate.version)],
            ["bytes32", "bytes32"],
            hex(snapshot["blockNumber"]),
        )
        if ["0x" + h.hex() for h in hashes] != [candidate.manifest_hash, candidate.terms_root]:
            raise APIError(
                409,
                "ACTIVATION_STATE_MISMATCH",
                "The registry state does not match this candidate.",
            )
        return {"blockNumber": block_number, "blockHash": receipt["blockHash"], "active": snapshot}

    @verified_response
    def verify_project_projection(self, db, project) -> None:
        rows = db.scalars(
            select(AgreementCandidate).where(
                AgreementCandidate.project_id == project.id,
                AgreementCandidate.status.in_(["ACTIVE", "SUPERSEDED"]),
            )
        ).all()
        self.head()
        self._contract(project, "latest")
        for candidate in rows:
            from app.reconciliation.service import canonical_activation

            observation = canonical_activation(db, candidate)
            height = observation.block_number if observation else candidate.confirmed_block
            digest = observation.block_hash if observation else candidate.confirmed_block_hash
            block = self.rpc("eth_getBlockByNumber", [hex(height), False])
            if not block or block["hash"] != digest:
                raise APIError(
                    503, "CHAIN_REORG", "Confirmed agreement state needs chain reconciliation."
                )
