"""Owner-authorized LOCAL prototype only. No AI import, keystore or public signer.

The node holds disposable unlocked Anvil identities. Off-chain mandates do not
revoke permissionless contract calls or protect against a compromised local node.
"""

import json
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit
from uuid import UUID

import httpx
import rfc8785
from eth_abi import decode, encode
from eth_account import Account
from eth_account.messages import encode_defunct
from eth_hash.auto import keccak
from pydantic import ConfigDict, Field, model_validator

from app.agreements.chain import selector
from app.api.schemas import Input
from app.protocol.schemas import Address, Bytes32
from app.settlement import journal_integrity as integrity
from app.settlement.chain import MILESTONE_TYPE, TRANCHE_TYPE

FEE_CAP = 5_000_000_000_000_000


class Denied(RuntimeError):
    """Safe fixed code only; no RPC bodies, credentials or signing material."""


class Mandate(Input):
    model_config = ConfigDict(extra="forbid", strict=True)
    mandateId: UUID
    idempotencyId: UUID
    authorizationNonce: Bytes32
    purpose: Literal["GUILDFLOW_ISOLATED_LOCAL_CLAIM"]
    chainId: Literal[31337]
    genesisHash: Bytes32
    principal: Address
    executor: Address
    registry: Address
    evidence: Address
    escrow: Address
    token: Address
    registryCodeHash: Bytes32
    evidenceCodeHash: Bytes32
    escrowCodeHash: Bytes32
    tokenCodeHash: Bytes32
    projectId: Bytes32
    milestoneId: Bytes32
    payee: Address
    client: Address
    action: Literal["claim"]
    agreementVersion: int = Field(ge=1, le=1_000_000_000)
    manifestHash: Bytes32
    termsHash: Bytes32
    amount: int = Field(gt=0, le=2_000_000)
    award: int = Field(ge=0, le=2_000_000)
    maxSettlement: int = Field(gt=0, le=2_000_000)
    issuedAt: int = Field(gt=0, le=9_999_999_999)
    expiresAt: int = Field(gt=0, le=9_999_999_999)
    maxGas: int = Field(gt=21000, le=300000)
    maxGasPrice: int = Field(gt=0, le=1_000_000_000_000)
    cumulativeFeeBudget: int = Field(gt=0, le=FEE_CAP)
    maximumOriginalExecutions: Literal[1] = 1
    maximumReplacements: Literal[0] = 0

    @model_validator(mode="after")
    def bounds(self):
        if not self.issuedAt < self.expiresAt <= self.issuedAt + 7200:
            raise ValueError("Mandate lifetime exceeds two hours")
        if self.award > self.amount or self.amount > self.maxSettlement:
            raise ValueError("Settlement bound mismatch")
        if self.principal != self.client or self.executor in {self.client, self.payee}:
            raise ValueError("Separate gas-only executor and client principal required")
        return self

    def message(self):
        return encode_defunct(
            primitive=b"GuildFlow Local Mandate v1\n" + rfc8785.dumps(self.model_dump(mode="json"))
        )


class LocalRPC:
    def __init__(self, url):
        parsed = urlsplit(url)
        if (
            parsed.scheme != "http"
            or parsed.hostname != "127.0.0.1"
            or not parsed.port
            or parsed.username
            or parsed.password
            or parsed.path not in {"", "/"}
            or parsed.query
            or parsed.fragment
        ):
            raise Denied("LOOPBACK_RPC_REQUIRED")
        self.url = url
        self.client = httpx.Client(timeout=10, follow_redirects=False, trust_env=False)

    def __call__(self, method, params):
        try:
            response = self.client.post(
                self.url,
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
                raise Denied(
                    "RPC_REJECTED"
                    if method in {"eth_call", "eth_estimateGas"}
                    else "RPC_UNAVAILABLE"
                )
            return body["result"]
        except Denied:
            raise
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            raise Denied("RPC_UNAVAILABLE") from None


class Journal:
    """One local durable authorization store, separate from owner PostgreSQL."""

    def __init__(self, path, *, integrity_key=None, environment="fixture", create=True):
        if environment not in {"fixture", "operator"}:
            raise Denied("JOURNAL_ENVIRONMENT_MISMATCH")
        if (integrity_key is not None and len(integrity_key) != 32) or (
            environment == "operator" and integrity_key is None
        ):
            raise Denied("JOURNAL_PROTECTION_KEY_REQUIRED")
        target = Path(path)
        if target.is_symlink() or not target.parent.is_dir():
            raise Denied("JOURNAL_PATH_UNSAFE")
        self.path, self.integrity_key, self.environment = (
            str(target.resolve()),
            integrity_key,
            environment,
        )
        if not target.exists():
            if not create:
                raise Denied("JOURNAL_MISSING_NO_RECONSTRUCTION")
            # Exclusive create: a missing/empty historical file is never initialized.
            descriptor = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            os.close(descriptor)
            db = self._connect()
            try:
                self._initialize(db)
            finally:
                db.close()
        with self.connection():
            pass

    @classmethod
    def operator(cls, path, key_file, *, create=False):
        from app.core.private_files import PrivateFileError, private_directory, private_file
        from app.settlement.journal_backup import protection_key

        try:
            private_directory(Path(path).parent, operator=True)
            key = protection_key(key_file)
            if Path(path).exists():
                private_file(path)
            result = cls(path, integrity_key=key, environment="operator", create=create)
            private_file(path)
            return result
        except (PrivateFileError, integrity.JournalFault) as exc:
            raise Denied(str(exc)) from None

    def _initialize(self, db):
        db.executescript("""
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS mandates (
                    id TEXT PRIMARY KEY, digest TEXT NOT NULL, document TEXT NOT NULL,
                    principal TEXT NOT NULL, authorization_nonce TEXT NOT NULL,
                    signature TEXT NOT NULL,
                    UNIQUE(principal,authorization_nonce));
                CREATE TABLE IF NOT EXISTS revocations (id TEXT PRIMARY KEY, at INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS executions (
                    id TEXT PRIMARY KEY, mandate_id TEXT UNIQUE NOT NULL,
                    genesis TEXT NOT NULL, executor TEXT NOT NULL, nonce INTEGER NOT NULL,
                    start_block INTEGER NOT NULL, tx TEXT NOT NULL, snapshot TEXT NOT NULL,
                    reserved_fee INTEGER NOT NULL,
                    UNIQUE(genesis,executor,nonce));
                CREATE TABLE IF NOT EXISTS events (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT, mandate_id TEXT NOT NULL,
                    state TEXT NOT NULL, at INTEGER NOT NULL, data TEXT NOT NULL);
            """)
        integrity.initialize(db, self.environment)
        for table in [*integrity.TABLES, "integrity_seals"]:
            for verb in ["UPDATE", "DELETE"]:
                db.execute(
                    f"CREATE TRIGGER IF NOT EXISTS immutable_{table}_{verb} "
                    f"BEFORE {verb} ON {table} BEGIN "
                    "SELECT RAISE(ABORT,'append-only executor history'); END"
                )
        integrity.seal(db, self.integrity_key)

    def _connect(self):
        db = sqlite3.connect(self.path, timeout=20, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA synchronous=FULL")
        return db

    @contextmanager
    def connection(self):
        # Refuse deletion/empty recreation even after an instance has been opened.
        if not Path(self.path).is_file() or Path(self.path).stat().st_size == 0:
            raise Denied("JOURNAL_MISSING_NO_RECONSTRUCTION")
        if any(
            Path(p).exists() and Path(p).stat().st_size > 32 * 1024 * 1024
            for p in [self.path, self.path + "-wal"]
        ):
            raise Denied("JOURNAL_RESOURCE_LIMIT")
        db = self._connect()
        try:
            integrity.verify(db, self.integrity_key, self.environment)
            yield db
            integrity.verify(db, self.integrity_key, self.environment)
        except integrity.JournalFault as exc:
            raise Denied(str(exc)) from None
        except sqlite3.DatabaseError as exc:
            if isinstance(exc, sqlite3.IntegrityError):
                raise
            raise Denied("JOURNAL_CORRUPT") from None
        finally:
            db.close()

    def event(self, db, mandate_id, state, data=None):
        owns_transaction = not db.in_transaction
        if owns_transaction:
            db.execute("BEGIN IMMEDIATE")
        db.execute(
            "INSERT INTO events(mandate_id,state,at,data) VALUES(?,?,?,?)",
            (
                str(mandate_id),
                state,
                int(time.time()),
                json.dumps(data or {}, sort_keys=True),
            ),
        )
        integrity.seal(db, self.integrity_key)
        if owns_transaction:
            db.execute("COMMIT")

    def inspect(self):
        with self.connection() as db:
            return integrity.verify(db, self.integrity_key, self.environment)

    def permit_original(self, db):
        if db.execute("SELECT 1 FROM recoveries LIMIT 1").fetchone():
            raise Denied("RESTORED_JOURNAL_READBACK_ONLY")

    def register(self, mandate, signature):
        try:
            signer = Account.recover_message(mandate.message(), signature=signature).lower()
        except Exception:
            raise Denied("INVALID_PRINCIPAL_SIGNATURE") from None
        if signer != mandate.principal:
            raise Denied("INVALID_PRINCIPAL_SIGNATURE")
        # A separate local authorization domain, not an agreement/evidence hash.
        # Strict bounded integer fields are within JCS's exact integer range.
        document = rfc8785.dumps(mandate.model_dump(mode="json")).decode()
        fingerprint = keccak(document.encode()).hex()
        with self.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            prior = db.execute(
                "SELECT digest FROM mandates WHERE id=?", (str(mandate.mandateId),)
            ).fetchone()
            if prior:
                if prior["digest"] != fingerprint:
                    raise Denied("MANDATE_SUBSTITUTION")
                return
            self.permit_original(db)
            try:
                db.execute(
                    "INSERT INTO mandates VALUES(?,?,?,?,?,?)",
                    (
                        str(mandate.mandateId),
                        fingerprint,
                        document,
                        signer,
                        mandate.authorizationNonce,
                        signature,
                    ),
                )
            except sqlite3.IntegrityError:
                raise Denied("AUTHORIZATION_REPLAY") from None
            self.event(db, mandate.mandateId, "AUTHORIZED", {"mandateHash": fingerprint})
            db.execute("COMMIT")

    def revoke(self, mandate_id, signature):
        with self.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT principal FROM mandates WHERE id=?", (str(mandate_id),)
            ).fetchone()
            message = encode_defunct(text="GuildFlow Local Revoke v1\n" + str(mandate_id))
            try:
                signer = Account.recover_message(message, signature=signature).lower()
            except Exception:
                raise Denied("INVALID_REVOCATION") from None
            if not row or signer != row["principal"]:
                raise Denied("INVALID_REVOCATION")
            db.execute(
                "INSERT OR IGNORE INTO revocations VALUES(?,?)",
                (
                    str(mandate_id),
                    int(time.time()),
                ),
            )
            self.event(db, mandate_id, "REVOKED")
            db.execute("COMMIT")


class Executor:
    def __init__(self, journal, rpc):
        self.journal, self.rpc = journal, rpc

    def call(self, address, method, types=(), values=(), outputs=("uint256",), tag="latest"):
        data = selector(method) + encode(types, values).hex()
        return decode(
            outputs,
            bytes.fromhex(
                self.rpc(
                    "eth_call",
                    [
                        {"to": address, "data": data},
                        tag,
                    ],
                )[2:]
            ),
        )

    def local(self, mandate):
        if int(self.rpc("eth_chainId", []), 16) != 31337:
            raise Denied("WRONG_CHAIN")
        if "anvil" not in self.rpc("web3_clientVersion", []).lower():
            raise Denied("ANVIL_REQUIRED")
        genesis = self.rpc("eth_getBlockByNumber", ["0x0", False])
        if not genesis or genesis["hash"] != mandate.genesisHash:
            raise Denied("CHAIN_IDENTITY_CHANGED")

    def snapshot(self, mandate, eligible=True):
        self.local(mandate)
        head = self.rpc("eth_getBlockByNumber", ["latest", False])
        tag, timestamp = head["number"], int(head["timestamp"], 16)
        if abs(int(time.time()) - timestamp) > 300:
            raise Denied("STALE_CHAIN_TIME")
        for field in ["registry", "evidence", "escrow", "token"]:
            code = self.rpc("eth_getCode", [getattr(mandate, field), tag])
            if code == "0x" or "0x" + keccak(bytes.fromhex(code[2:])).hex() != getattr(
                mandate,
                field + "CodeHash",
            ):
                raise Denied("CONTRACT_IDENTITY_CHANGED")
        for address, binding, expected in [
            (mandate.escrow, "token()", mandate.token),
            (mandate.escrow, "agreementRegistry()", mandate.registry),
            (mandate.escrow, "evidenceRegistry()", mandate.evidence),
            (mandate.evidence, "agreementRegistry()", mandate.registry),
        ]:
            if self.call(address, binding, outputs=("address",), tag=tag)[0] != expected:
                raise Denied("CONSTRUCTOR_BINDING_CHANGED")
        if self.call(mandate.token, "decimals()", tag=tag)[0] != 6:
            raise Denied("LOCAL_TOKEN_DECIMALS")
        project, milestone = (
            bytes.fromhex(mandate.projectId[2:]),
            bytes.fromhex(mandate.milestoneId[2:]),
        )
        version = self.call(
            mandate.registry, "activeVersion(bytes32)", ["bytes32"], [project], tag=tag
        )[0]
        commitment = self.call(
            mandate.registry,
            "getVersion(bytes32,uint256)",
            ["bytes32", "uint256"],
            [project, version],
            ["(bytes32,bytes32)"],
            tag,
        )[0]
        m = self.call(
            mandate.escrow,
            "getMilestone(bytes32,bytes32)",
            ["bytes32", "bytes32"],
            [project, milestone],
            [MILESTONE_TYPE],
            tag,
        )[0]
        if (
            mandate.executor == m[9]
            or self.call(
                mandate.registry,
                "isContributor(bytes32,address)",
                ["bytes32", "address"],
                [project, mandate.executor],
                ["bool"],
                tag,
            )[0]
        ):
            raise Denied("EXECUTOR_MUST_BE_SEPARATE_IDENTITY")
        if (
            version != mandate.agreementVersion
            or "0x" + commitment[0].hex() != mandate.manifestHash
            or not m[0]
            or m[1] != mandate.agreementVersion
            or "0x" + m[2].hex() != mandate.termsHash
            or m[8] != mandate.client
        ):
            raise Denied("SIGNED_TERMS_CHANGED")
        tranches = {}
        for payee in m[10]:
            t = self.call(
                mandate.escrow,
                "getTranche(bytes32,bytes32,address)",
                ["bytes32", "bytes32", "address"],
                [project, milestone, payee],
                [TRANCHE_TYPE],
                tag,
            )[0]
            tranches[payee] = ["0x" + x.hex() if isinstance(x, bytes) else x for x in t]
        t = tranches.get(mandate.payee)
        if not t or t[0] != mandate.amount:
            raise Denied("TRANCHE_SUBSTITUTION")
        if eligible and not (
            t[2] == 3
            and timestamp >= t[5] + m[6]
            and mandate.award == t[0]
            or t[2] == 5
            and mandate.award == t[7]
        ):
            raise Denied("CLAIM_NOT_ELIGIBLE")
        balances = {
            a: self.call(mandate.token, "balanceOf(address)", ["address"], [a], tag=tag)[0]
            for a in {mandate.payee, mandate.client, mandate.executor, mandate.escrow}
        }
        if balances[mandate.executor] != 0:
            raise Denied("EXECUTOR_MUST_BE_GAS_ONLY")
        totals = [
            self.call(mandate.escrow, name + "()", tag=tag)[0]
            for name in ["totalFunded", "totalOutstanding", "totalPaid", "totalRefunded"]
        ]
        if totals[0] != sum(totals[1:]):
            raise Denied("CONSERVATION_MISMATCH")
        if self.rpc("eth_getBlockByNumber", [tag, False])["hash"] != head["hash"]:
            raise Denied("CANONICAL_BLOCK_CHANGED")
        return {
            "block": tag,
            "blockHash": head["hash"],
            "timestamp": timestamp,
            "balances": balances,
            "totals": totals,
            "tranches": tranches,
        }

    def execute(self, mandate_id):
        with self.journal.connection() as db:
            row = db.execute(
                "SELECT document FROM mandates WHERE id=?", (str(mandate_id),)
            ).fetchone()
            if not row:
                raise Denied("UNKNOWN_MANDATE")
            mandate = Mandate.model_validate_json(row["document"])
            previous = db.execute(
                "SELECT id FROM executions WHERE mandate_id=?", (str(mandate_id),)
            ).fetchone()
            if not previous:
                self.journal.permit_original(db)
        if previous:
            return self.reconcile(mandate_id)  # never signs/sends again
        before = self.snapshot(mandate)
        now = int(time.time())
        if (
            not mandate.issuedAt <= now < mandate.expiresAt
            or before["timestamp"] >= mandate.expiresAt
        ):
            raise Denied("MANDATE_EXPIRED_OR_NOT_YET_VALID")
        nonce = int(self.rpc("eth_getTransactionCount", [mandate.executor, "pending"]), 16)
        if nonce != int(self.rpc("eth_getTransactionCount", [mandate.executor, "latest"]), 16):
            raise Denied("PENDING_NONCE_CONFLICT")
        price = int(self.rpc("eth_gasPrice", []), 16)
        if price > mandate.maxGasPrice:
            raise Denied("GAS_PRICE_BOUND")
        tx = {
            "from": mandate.executor,
            "to": mandate.escrow,
            "value": "0x0",
            "data": selector("claim(bytes32,bytes32,address)")
            + encode(
                ["bytes32", "bytes32", "address"],
                [
                    bytes.fromhex(mandate.projectId[2:]),
                    bytes.fromhex(mandate.milestoneId[2:]),
                    mandate.payee,
                ],
            ).hex(),
            "nonce": hex(nonce),
            "gasPrice": hex(price),
            "chainId": hex(31337),
        }
        # Bound node defaults during simulation as well as the final transaction.
        tx["gas"] = hex(mandate.maxGas)
        self.rpc("eth_call", [tx, before["block"]])
        gas = (int(self.rpc("eth_estimateGas", [tx]), 16) * 12 + 9) // 10
        if gas > mandate.maxGas or gas * price > mandate.cumulativeFeeBudget:
            raise Denied("GAS_BUDGET_BOUND")
        balance = int(self.rpc("eth_getBalance", [mandate.executor, "latest"]), 16)
        if not gas * price <= balance <= FEE_CAP:
            raise Denied("GAS_ONLY_BALANCE_BOUND")
        tx["gas"] = hex(gas)
        with self.journal.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            self.journal.permit_original(db)
            if db.execute("SELECT 1 FROM revocations WHERE id=?", (str(mandate_id),)).fetchone():
                raise Denied("MANDATE_REVOKED")
            if db.execute(
                "SELECT 1 FROM executions WHERE mandate_id=?", (str(mandate_id),)
            ).fetchone():
                db.execute("ROLLBACK")
                return self.reconcile(mandate_id)
            try:
                db.execute(
                    "INSERT INTO executions VALUES(?,?,?,?,?,?,?,?,?)",
                    (
                        str(mandate.idempotencyId),
                        str(mandate_id),
                        mandate.genesisHash,
                        mandate.executor,
                        nonce,
                        int(before["block"], 16),
                        json.dumps(tx, sort_keys=True),
                        json.dumps(before),
                        gas * price,
                    ),
                )
            except sqlite3.IntegrityError:
                raise Denied("EXECUTION_REPLAY_OR_NONCE_CONFLICT") from None
            self.journal.event(
                db, mandate_id, "RESERVED", {"nonce": nonce, "maximumFee": gas * price}
            )
            db.execute("COMMIT")
        # Reservation survives uncertain send. Revocation and send are serialized.
        with self.journal.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                if db.execute(
                    "SELECT 1 FROM revocations WHERE id=?", (str(mandate_id),)
                ).fetchone():
                    raise Denied("MANDATE_REVOKED")
                if int(time.time()) >= mandate.expiresAt:
                    raise Denied("MANDATE_EXPIRED_OR_NOT_YET_VALID")
                fresh = self.snapshot(mandate)
                if not mandate.issuedAt <= fresh["timestamp"] < mandate.expiresAt:
                    raise Denied("MANDATE_EXPIRED_OR_NOT_YET_VALID")
                if (
                    int(self.rpc("eth_getTransactionCount", [mandate.executor, "pending"]), 16)
                    != nonce
                ):
                    raise Denied("PENDING_NONCE_CONFLICT")
                self.rpc("eth_call", [tx, "latest"])
                tx_hash = self.rpc("eth_sendTransaction", [tx])
                self.journal.event(db, mandate_id, "PENDING", {"transactionHash": tx_hash})
            except Denied as exc:
                self.journal.event(db, mandate_id, "UNAVAILABLE", {"reason": str(exc)})
            finally:
                db.execute("COMMIT")
        return self.reconcile(mandate_id)

    def reconcile(self, mandate_id):
        with self.journal.connection() as db:
            grant = db.execute(
                "SELECT document FROM mandates WHERE id=?", (str(mandate_id),)
            ).fetchone()
            row = db.execute(
                "SELECT * FROM executions WHERE mandate_id=?", (str(mandate_id),)
            ).fetchone()
            if not grant or not row:
                raise Denied("UNKNOWN_EXECUTION")
            mandate = Mandate.model_validate_json(grant["document"])
            tx, before = json.loads(row["tx"]), json.loads(row["snapshot"])
            events = db.execute(
                "SELECT data FROM events WHERE mandate_id=? ORDER BY sequence", (str(mandate_id),)
            ).fetchall()
        result = {"state": "PENDING", "transactionHash": None}
        try:
            self.local(mandate)
            hashes = [json.loads(e["data"]).get("transactionHash") for e in events]
            tx_hash = next((h for h in reversed(hashes) if h), None)
            head = self.rpc("eth_getBlockByNumber", ["latest", False])
            if not tx_hash:
                # Uncertain send: bounded nonce readback, never another broadcast.
                start, end = row["start_block"], int(head["number"], 16)
                if end - start > 256:
                    raise Denied("READBACK_WINDOW_EXCEEDED")
                for height in range(start, end + 1):
                    block = self.rpc("eth_getBlockByNumber", [hex(height), True])
                    for candidate in block["transactions"]:
                        if (
                            candidate["from"].lower() == mandate.executor
                            and int(candidate["nonce"], 16) == row["nonce"]
                        ):
                            tx_hash = candidate["hash"]
                            break
            result["transactionHash"] = tx_hash
            if tx_hash:
                actual = self.rpc("eth_getTransactionByHash", [tx_hash])
                if not actual:
                    raise Denied("TRANSACTION_UNAVAILABLE")
                if actual.get("hash") != tx_hash or int(actual.get("chainId", "0x0"), 16) != 31337:
                    raise Denied("EXTERNAL_NONCE_PAYLOAD_CONFLICT")
                for field in ["from", "to", "nonce", "value", "gas", "gasPrice"]:
                    if str(actual[field]).lower() != tx[field].lower():
                        raise Denied("EXTERNAL_NONCE_PAYLOAD_CONFLICT")
                if actual.get("input", actual.get("data")) != tx["data"]:
                    raise Denied("EXTERNAL_NONCE_PAYLOAD_CONFLICT")
                receipt = self.rpc("eth_getTransactionReceipt", [tx_hash])
                if receipt:
                    canonical = self.rpc("eth_getBlockByNumber", [receipt["blockNumber"], False])
                    if (
                        not canonical
                        or canonical["hash"] != receipt["blockHash"]
                        or receipt["transactionHash"] != tx_hash
                        or receipt["from"].lower() != mandate.executor
                        or receipt["to"].lower() != mandate.escrow
                    ):
                        raise Denied("NONCANONICAL_RECEIPT")
                    if int(head["number"], 16) < int(receipt["blockNumber"], 16) + 1:
                        return self.record(mandate_id, result)
                    fee = int(receipt["gasUsed"], 16) * int(receipt["effectiveGasPrice"], 16)
                    if fee > row["reserved_fee"]:
                        raise Denied("RECEIPT_FEE_BOUND")
                    result["actualFee"] = fee
                    if int(receipt["status"], 16) == 0:
                        result["state"] = "REVERTED"
                    else:
                        self.verify_settlement(mandate, before, receipt)
                        result["state"] = "CONFIRMED"
                        result["blockHash"] = receipt["blockHash"]
                elif (
                    int(self.rpc("eth_getTransactionCount", [mandate.executor, "latest"]), 16)
                    > row["nonce"]
                ):
                    raise Denied("EXTERNAL_NONCE_PAYLOAD_CONFLICT")
        except Denied as exc:
            result["state"] = "CONFLICT" if "CONFLICT" in str(exc) else "UNAVAILABLE"
            result["reason"] = str(exc)
        except (ValueError, KeyError, TypeError, IndexError):
            result.update(state="UNAVAILABLE", reason="MALFORMED_CHAIN_RESPONSE")
        return self.record(mandate_id, result)

    def record(self, mandate_id, result):
        with self.journal.connection() as db:
            self.journal.event(db, mandate_id, result["state"], result)
        return result

    def verify_settlement(self, mandate, before, receipt):
        if (
            self.rpc("eth_getBlockByNumber", [before["block"], False])["hash"]
            != before["blockHash"]
        ):
            raise Denied("PRESTATE_REORG")
        after = self.snapshot(mandate, eligible=False)
        own = after["tranches"][mandate.payee]
        refund = mandate.amount - mandate.award
        if (
            own[2] not in {6, 7}
            or own[11:] != [mandate.award, refund]
            or any(
                after["tranches"].get(p) != t
                for p, t in before["tranches"].items()
                if p != mandate.payee
            )
        ):
            raise Denied("SETTLEMENT_OR_UNRELATED_TRANCHE_MISMATCH")
        for address, delta in [
            (mandate.payee, mandate.award),
            (mandate.client, refund),
            (mandate.escrow, -mandate.amount),
        ]:
            if after["balances"][address] - before["balances"][address] != delta:
                raise Denied("FIXED_RECIPIENT_CONSERVATION_MISMATCH")
        expected = [
            before["totals"][0],
            before["totals"][1] - mandate.amount,
            before["totals"][2] + mandate.award,
            before["totals"][3] + refund,
        ]
        if after["totals"] != expected:
            raise Denied("CONSERVATION_MISMATCH")
        topic = "0x" + keccak(b"TrancheSettled(bytes32,bytes32,address,uint256,uint256)").hex()
        topics = [topic, mandate.projectId, mandate.milestoneId, "0x" + mandate.payee[2:].zfill(64)]
        matching = [
            log
            for log in receipt["logs"]
            if log["address"].lower() == mandate.escrow
            and log["topics"] == topics
            and not log.get("removed", False)
        ]
        if len(matching) != 1 or decode(
            ["uint256", "uint256"],
            bytes.fromhex(
                matching[0]["data"][2:],
            ),
        ) != (mandate.award, refund):
            raise Denied("SETTLEMENT_EVENT_MISMATCH")
