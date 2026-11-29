"""Owner-console-only testnet operator. Never exports keys or accepts password arguments.

Public mode is fixed to Aevum and the six existing encrypted wallets. Local rehearsal
uses ephemeral synthetic accounts and the same HTTP/API scenario. Public JSON journals
contain transaction inputs/hashes/receipts, never signing material or session cookies.
"""

import argparse
import getpass
import json
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

import httpx
from eth_abi import decode, encode
from eth_account import Account
from eth_hash.auto import keccak
from eth_keyfile.exceptions import EthKeyfileValueError
from eth_utils import to_checksum_address

from app.agreements.chain import selector

ROOT = Path(__file__).resolve().parents[2]
ROLES = ["deployer", "client", "contributor-1-lead", "contributor-2", "contributor-3", "resolver"]
RPC = "https://rpc-test.qday.info"
TOKEN = "0x456569838f1d43009a91eba4263147afd7233483"
FEE_CAP = 50_000_000_000_000_000  # 0.05 tQDAY total fees, separate from native distribution.
DISTRIBUTION = 20_000_000_000_000_000  # 0.02 tQDAY per submitting actor.
ZERO_ADDRESS = "0x" + "00" * 20


class ContractReverted(RuntimeError):
    pass


class UnlockMismatch(RuntimeError):
    pass


def unlock_keyfile(path, expected_address, password):
    try:
        raw = bytearray(Account.decrypt(path.read_text(), password))
    except EthKeyfileValueError as error:
        if str(error) == "MAC mismatch":
            raise UnlockMismatch("KEYSTORE_PASSWORD_MISMATCH") from None
        raise RuntimeError("KEYSTORE_FORMAT_UNSUPPORTED") from None
    try:
        account = Account.from_key(raw)
        require(account.address.lower() == expected_address, "KEYSTORE_ADDRESS_MISMATCH")
        return account
    finally:
        raw[:] = b"\0" * len(raw)


def require(condition, code):
    if not condition:
        raise RuntimeError(code)


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def runtime_matches(artifact, actual):
    expected = artifact["deployedBytecode"]["object"]
    if len(actual) != len(expected):
        return False
    for refs in artifact["deployedBytecode"].get("immutableReferences", {}).values():
        for ref in refs:
            start, size = 2 + ref["start"] * 2, ref["length"] * 2
            expected = expected[:start] + "0" * size + expected[start + size :]
            actual = actual[:start] + "0" * size + actual[start + size :]
    return actual.lower() == expected.lower()


class Run:
    def __init__(self, options):
        self.options = options
        self.local = options.local
        self.chain_id = 31337 if self.local else 44005
        self.url = "http://127.0.0.1:8545" if self.local else RPC
        self.deps = Path(options.dependencies).resolve()
        self.output = (
            ROOT
            / "docs/testing"
            / ("aevum-local-rehearsal.json" if self.local else "aevum-live.json")
        )
        self.http = httpx.Client(timeout=25, follow_redirects=False)
        self.accounts = {}
        self.addresses = {}
        self.token = TOKEN
        self.report = {
            "kind": "LOCAL_REHEARSAL_NOT_AEVUM" if self.local else "ACTUAL_AEVUM_INTEGRATION",
            "chainId": self.chain_id,
            "runId": uuid4().hex[:12],
            "startedAt": datetime.now(UTC).isoformat(),
            "status": "PREPARING",
            "transactions": {},
            "steps": {},
            "sourceCommit": self.git("rev-parse", "HEAD").strip(),
        }
        if not self.local and self.output.exists():
            self.report = json.loads(self.output.read_text(encoding="utf-8"))
            require(self.report["chainId"] == 44005, "INVALID_EXISTING_JOURNAL")
        self.check_chain()

    def git(self, *args):
        return subprocess.check_output(
            ["git", "-c", "safe.directory=" + ROOT.as_posix(), "-C", str(ROOT), *args],
            text=True,
        )

    def save(self, status=None):
        if status:
            self.report["status"] = status
        self.report["updatedAt"] = datetime.now(UTC).isoformat()
        atomic_json(self.output, self.report)

    def progress(self, message):
        self.report["progress"] = message
        self.save()
        print(message, flush=True)

    def rpc(self, method, params):
        require(self.local or not method.startswith(("anvil_", "evm_")), "NO_PUBLIC_CHEAT_METHODS")
        result = self.http.post(
            self.url, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
        )
        require(result.status_code == 200, "RPC_HTTP_UNAVAILABLE")
        data = result.json()
        if "error" in data:
            if method == "eth_call" and "revert" in data["error"].get("message", "").lower():
                raise ContractReverted("CONTRACT_CALL_REVERTED")
            raise RuntimeError("RPC_REJECTED_" + method)
        return data["result"]

    def check_chain(self):
        require(int(self.rpc("eth_chainId", []), 16) == self.chain_id, "WRONG_CHAIN")
        require(self.local or self.url == RPC, "UNAPPROVED_PUBLIC_RPC")

    def call(self, address, signature, types=(), values=(), outputs=("uint256",), tag="latest"):
        data = selector(signature) + encode(types, values).hex()
        return decode(
            outputs,
            bytes.fromhex(self.rpc("eth_call", [{"to": address, "data": data}, tag])[2:]),
        )

    def artifact(self, name):
        path = self.deps / f"contracts/out/{name}.sol/{name}.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def verify_build(self):
        require(
            (ROOT / "package-lock.json").read_bytes()
            == (self.deps / "package-lock.json").read_bytes(),
            "DEPENDENCY_LOCK_DRIFT",
        )
        for name in ["AgreementRegistry", "EvidenceRegistry", "MilestoneEscrow"]:
            compiled = self.artifact(name)
            metadata = compiled["metadata"]
            require(
                metadata["compiler"]["version"].startswith("0.8.30+")
                and metadata["settings"]["evmVersion"] == "paris",
                "COMPILER_TARGET_DRIFT",
            )
            for relative, source in metadata["sources"].items():
                if relative.startswith("src/"):
                    original = ROOT / "contracts" / relative
                elif relative.startswith("../node_modules/@openzeppelin/contracts/"):
                    original = self.deps / "contracts" / relative
                else:
                    raise RuntimeError("UNEXPECTED_COMPILED_SOURCE")
                require(
                    "0x" + keccak(original.read_bytes()).hex() == source["keccak256"],
                    "COMPILED_SOURCE_DRIFT",
                )

    def once(self, name, operation):
        if name not in self.report["steps"]:
            self.report["steps"][name] = operation()
            self.save()
        return self.report["steps"][name]

    def receipt(self, digest, unsigned):
        deadline = time.monotonic() + 300
        while time.monotonic() < deadline:
            row = self.rpc("eth_getTransactionReceipt", [digest])
            if row:
                require(row["status"] == "0x1", "TRANSACTION_REVERTED")
                require(row["transactionHash"].lower() == digest.lower(), "RECEIPT_HASH_MISMATCH")
                tx = self.rpc("eth_getTransactionByHash", [digest])
                require(
                    tx
                    and tx["from"].lower() == unsigned["from"].lower()
                    and (tx.get("to") or "").lower() == (unsigned.get("to") or "").lower()
                    and tx["input"].lower() == unsigned["data"].lower()
                    and int(tx["value"], 16) == unsigned["value"]
                    and int(tx["chainId"], 16) == self.chain_id
                    and int(tx["gas"], 16) == unsigned["gas"]
                    and int(tx["gasPrice"], 16) == unsigned["gasPrice"]
                    and int(tx["nonce"], 16) == unsigned["nonce"],
                    "RECEIPT_TRANSACTION_MISMATCH",
                )
                block = self.rpc("eth_getBlockByNumber", [row["blockNumber"], False])
                require(block and block["hash"] == row["blockHash"], "RECEIPT_REORGED")
                if int(self.rpc("eth_blockNumber", []), 16) >= int(row["blockNumber"], 16) + 1:
                    return row
            time.sleep(1)
        raise RuntimeError("CONFIRMATION_PENDING_RERUN_SAME_JOURNAL")

    def send(self, name, role, to=None, data="0x", value=0):
        self.check_chain()
        address = self.addresses[role]
        entry = self.report["transactions"].get(name)
        if entry:
            tx = entry["unsigned"]
            require(
                tx["from"] == address
                and tx.get("to") == to
                and tx["data"] == data
                and tx["value"] == value
                and tx["chainId"] == self.chain_id,
                "JOURNAL_ACTION_CHANGED",
            )
        else:
            latest = int(self.rpc("eth_getTransactionCount", [address, "latest"]), 16)
            pending = int(self.rpc("eth_getTransactionCount", [address, "pending"]), 16)
            require(latest == pending, "UNTRACKED_PENDING_NONCE")
            estimate_tx = {"from": address, "data": data, "value": hex(value)}
            if to:
                estimate_tx["to"] = to
            gas = (int(self.rpc("eth_estimateGas", [estimate_tx]), 16) * 12 + 9) // 10
            price = int(self.rpc("eth_gasPrice", []), 16)
            require(gas <= 8_000_000 and 0 < price <= 5_000_000_000, "GAS_POLICY_LIMIT")
            total = sum(
                t["unsigned"]["gas"] * t["unsigned"]["gasPrice"]
                for t in self.report["transactions"].values()
            )
            require(total + gas * price <= FEE_CAP, "TOTAL_FEE_CAP")
            balance = int(self.rpc("eth_getBalance", [address, "pending"]), 16)
            require(balance >= value + gas * price, "INSUFFICIENT_TESTNET_GAS")
            tx = {
                "chainId": self.chain_id,
                "nonce": pending,
                "from": address,
                "data": data,
                "value": value,
                "gas": gas,
                "gasPrice": price,
            }
            if to:
                tx["to"] = to
            signed = self.accounts[role].sign_transaction(
                {
                    k: to_checksum_address(v) if k == "to" else v
                    for k, v in tx.items()
                    if k != "from"
                }
            )
            digest = "0x" + bytes(signed.hash).hex()
            entry = {"role": role, "unsigned": tx, "txHash": digest, "status": "SIGNED_NOT_SENT"}
            self.report["transactions"][name] = entry
            self.save()  # durable hash BEFORE broadcast; resume never invents another nonce
        digest = entry["txHash"]
        known = self.rpc("eth_getTransactionByHash", [digest])
        if not known:
            signed = self.accounts[role].sign_transaction(
                {
                    k: to_checksum_address(v) if k == "to" else v
                    for k, v in tx.items()
                    if k != "from"
                }
            )
            require("0x" + bytes(signed.hash).hex() == digest, "SIGNED_HASH_CHANGED")
            entry["status"] = "SUBMISSION_UNKNOWN"
            self.save()
            actual = self.rpc(
                "eth_sendRawTransaction", ["0x" + bytes(signed.raw_transaction).hex()]
            )
            require(actual.lower() == digest.lower(), "BROADCAST_HASH_MISMATCH")
        receipt = self.receipt(digest, tx)
        entry.update(status="CONFIRMED", receipt=receipt)
        if not self.local:
            entry["explorer"] = "https://explorer-test.qday.info/tx/" + digest
        self.save()
        self.progress("Confirmed " + name + ": " + digest)
        return receipt

    def wallet_setup(self):
        if self.local:
            require(urlsplit(self.url).hostname == "127.0.0.1", "LOCAL_LOOPBACK_REQUIRED")
            for role in ROLES:
                self.accounts[role] = Account.create()
                self.addresses[role] = self.accounts[role].address.lower()
            self.rpc("anvil_setBalance", [self.addresses["deployer"], hex(10**18)])
            row = self.send(
                "LOCAL_MOCK_TOKEN",
                "deployer",
                data=self.artifact("MockToken")["bytecode"]["object"],
            )
            self.token = row["contractAddress"].lower()
        else:
            require(sys.stdin.isatty(), "INTERACTIVE_OWNER_CONSOLE_REQUIRED")
            require(
                not self.git("status", "--porcelain").strip(), "CLEAN_COMMITTED_SOURCE_REQUIRED"
            )
            # The validator verifies actual protected NTFS directory/file ACLs before any unlock.
            subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-File",
                    str(ROOT / "scripts/new-aevum-wallets.ps1"),
                    "-ValidateOnly",
                ],
                check=True,
            )
            manifest = json.loads((ROOT / "deployments/aevum/wallets.public.json").read_text())
            self.addresses = {w["role"]: w["address"] for w in manifest["wallets"]}
            require(
                set(self.addresses) == set(ROLES) and len(set(self.addresses.values())) == 6,
                "SIX_DISTINCT_EXISTING_WALLETS_REQUIRED",
            )
            rehearsal = json.loads((ROOT / "docs/testing/aevum-local-rehearsal.json").read_text())
            require(rehearsal["status"] == "PASS", "COMPLETE_LOCAL_REHEARSAL_REQUIRED")
            gas_units = (
                sum(
                    t["unsigned"]["gas"]
                    for n, t in rehearsal["transactions"].items()
                    if not n.startswith("LOCAL_")
                )
                * 2
            )
            gas_price = int(self.rpc("eth_gasPrice", []), 16)
            estimate = gas_units * gas_price
            require(estimate <= FEE_CAP, "REHEARSAL_EXCEEDS_FEE_CAP")
            require(
                int(self.rpc("eth_getBalance", [self.addresses["deployer"], "latest"]), 16)
                >= 5 * DISTRIBUTION + FEE_CAP,
                "DEPLOYER_RESERVE_REQUIRED",
            )
            self.report["gasPlan"] = {
                "basis": "Full local rehearsal, double buffered gas limits",
                "gasUnits": str(gas_units),
                "gasPriceUnits": str(gas_price),
                "estimatedFeeUnits": str(estimate),
                "feeCapUnits": str(FEE_CAP),
                "nativeDistributionUnits": str(5 * DISTRIBUTION),
            }
            vault = Path(os.environ["LOCALAPPDATA"]) / "GuildFlow/keystores/aevum"
            for role in ROLES:
                for attempt in range(3):
                    self.progress(
                        "Unlock existing " + role + " locally; password characters stay hidden."
                    )
                    password = getpass.getpass("Encryption password for " + role + ": ")
                    try:
                        self.accounts[role] = unlock_keyfile(
                            vault / role, self.addresses[role], password
                        )
                        break
                    except UnlockMismatch:
                        print(
                            "That password did not unlock this keystore. File unchanged. "
                            "Use the original password; check keyboard layout/Caps Lock.",
                            flush=True,
                        )
                        if attempt == 2:
                            raise RuntimeError("KEYSTORE_PASSWORD_MISMATCH_" + role) from None
                    finally:
                        del password
        self.report["wallets"] = self.addresses
        self.report["token"] = self.token
        require(self.call(self.token, "decimals()", outputs=["uint8"])[0] == 6, "TOKEN_DECIMALS")
        self.save("RUNNING")

    def distribute(self):
        for role in ROLES[1:]:
            self.send("GAS_" + role, "deployer", self.addresses[role], value=DISTRIBUTION)
        data = (
            selector("transfer(address,uint256)")
            + encode(["address", "uint256"], [self.addresses["client"], 2_000_000]).hex()
        )
        self.send("TOKEN_TO_CLIENT", "deployer", self.token, data)

    def node(self, *arguments):
        result = subprocess.run(
            ["node", *map(str, arguments)],
            cwd=self.deps,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        require(result.returncode == 0, "NODE_VERIFICATION_FAILED")
        return result.stdout

    def deploy(self):
        deployed = {}
        for name in ["AgreementRegistry", "EvidenceRegistry", "MilestoneEscrow"]:
            args, types = [], []
            if name == "EvidenceRegistry":
                args, types = (
                    [deployed["AgreementRegistry"]["address"], ZERO_ADDRESS],
                    ["address"] * 2,
                )
            elif name == "MilestoneEscrow":
                args = [
                    self.token,
                    deployed["AgreementRegistry"]["address"],
                    deployed["EvidenceRegistry"]["address"],
                ]
                types = ["address"] * 3
            artifact = self.artifact(name)
            creation = artifact["bytecode"]["object"] + encode(types, args).hex()
            receipt = self.send("DEPLOY_" + name, "deployer", data=creation)
            address = receipt["contractAddress"].lower()
            code = self.rpc("eth_getCode", [address, "latest"])
            require(runtime_matches(artifact, code), "DEPLOYED_RUNTIME_MISMATCH")
            bindings = (
                [("agreementRegistry()", args[0]), ("anchorOperator()", args[1])]
                if name == "EvidenceRegistry"
                else [
                    ("token()", args[0]),
                    ("agreementRegistry()", args[1]),
                    ("evidenceRegistry()", args[2]),
                ]
                if name == "MilestoneEscrow"
                else []
            )
            for method, expected in bindings:
                require(
                    self.call(address, method, outputs=["address"])[0].lower() == expected,
                    "CONSTRUCTOR_BINDING_MISMATCH",
                )
            row = {
                "contract": name,
                "chainId": self.chain_id,
                "address": address,
                "codeHash": "0x" + keccak(bytes.fromhex(code[2:])).hex(),
                "deploymentTx": receipt["transactionHash"],
                "deploymentBlock": str(int(receipt["blockNumber"], 16)),
                "blockHash": receipt["blockHash"],
                "sourceCommit": self.report["sourceCommit"],
            }
            if not self.local:
                prefix = {
                    "AgreementRegistry": "registry",
                    "EvidenceRegistry": "evidence",
                    "MilestoneEscrow": "escrow",
                }[name]
                prepared = ROOT / f"deployments/aevum/{prefix}-unsigned.json"
                tx = self.report["transactions"]["DEPLOY_" + name]["unsigned"]
                from eth_utils import keccak as eth_keccak
                from eth_utils import to_bytes

                # Existing verifier binds creation/runtime, receipt and constructor inputs.
                prepared_data = {
                    "kind": "AEVUM_UNSIGNED_COMPONENT_DEPLOYMENT",
                    "contract": name,
                    "chainId": 44005,
                    "sourceCommit": self.report["sourceCommit"],
                    "deployer": to_checksum_address(self.addresses["deployer"]),
                    "creationCodeHash": "0x" + eth_keccak(to_bytes(hexstr=creation)).hex(),
                    "constructorArgs": args,
                    "expectedContract": address,
                    "dependencyManifests": {
                        "registry": deployed.get("AgreementRegistry"),
                        "evidence": deployed.get("EvidenceRegistry"),
                    },
                    "unsignedTransaction": {
                        "from": to_checksum_address(self.addresses["deployer"]),
                        "chainId": "0xabe5",
                        "nonce": hex(tx["nonce"]),
                        "value": "0x0",
                        "data": creation,
                    },
                }
                atomic_json(prepared, prepared_data)
                target = ROOT / f"deployments/aevum/{prefix}.json"
                self.node(
                    "scripts/aevum-suite.mjs",
                    "record",
                    "--prepared",
                    prepared,
                    "--tx",
                    receipt["transactionHash"],
                    "--out",
                    target,
                )
                row = json.loads(target.read_text())
            deployed[name] = row
            self.report["deployment"] = deployed
            self.save()
        return deployed

    def configure(self):
        d = self.report["deployment"]
        public = {
            "GUILDFLOW_RPC_URL": self.url if not self.local else "http://anvil:8545",
            "GUILDFLOW_CHAIN_ID": str(self.chain_id),
            "GUILDFLOW_TOKEN_ADDRESS": self.token,
        }
        for name, key in [
            ("AgreementRegistry", "REGISTRY"),
            ("EvidenceRegistry", "EVIDENCE"),
            ("MilestoneEscrow", "ESCROW"),
        ]:
            public["GUILDFLOW_" + key + "_ADDRESS"] = d[name]["address"]
            public["GUILDFLOW_" + key + "_CODE_HASH"] = d[name]["codeHash"]
        env = ROOT / (".env.operator-local" if self.local else ".env.aevum-runtime")
        env.write_text("".join(k + "=" + v + "\n" for k, v in public.items()), encoding="utf-8")
        command = [
            "docker",
            "compose",
            "--env-file",
            str(env),
            "--env-file",
            str(ROOT / ".env.local-evidence"),
        ]
        github = Path(os.environ["LOCALAPPDATA"]) / "GuildFlow/secrets/github.env"
        if github.exists():
            command.extend(["--env-file", str(github)])
        result = subprocess.run(
            command + ["up", "-d", "--no-deps", "api", "worker"], cwd=ROOT, capture_output=True
        )
        require(result.returncode == 0, "LOCAL_SERVICE_CONFIGURATION_FAILED")
        for _ in range(60):
            try:
                if self.http.get("http://127.0.0.1:8000/health/ready").status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            time.sleep(1)
        raise RuntimeError("BACKEND_NOT_READY")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="store_true")
    parser.add_argument("--authorized-testnet", action="store_true")
    parser.add_argument(
        "--dependencies", default=str(Path(os.environ["TEMP"]) / "GuildFlow-phase0-20261129")
    )
    args = parser.parse_args()
    require(args.local or args.authorized_testnet, "EXPLICIT_TESTNET_AUTHORIZATION_REQUIRED")
    run = Run(args)
    try:
        if run.report["status"] == "PASS":
            print("This journal already completed. No unlock or additional transaction requested.")
            return
        run.verify_build()
        run.wallet_setup()
        run.distribute()
        run.deploy()
        run.configure()
        from scripts.aevum_scenario import scenario

        scenario(run)
        run.report.pop("failureCode", None)
        run.save("PASS")
        run.progress(
            "PASS: receipts, independent evidence proofs and financial conservation verified."
        )
    except Exception as error:
        # No traceback/request body/account representation; never serialize credentials.
        run.report["failureCode"] = (
            str(error) if isinstance(error, RuntimeError) else type(error).__name__
        )
        run.save("BLOCKED")
        print("Stopped safely: " + run.report["failureCode"], flush=True)
        raise SystemExit(1) from None
    finally:
        run.accounts.clear()
        run.http.close()


if __name__ == "__main__":
    # Keep exception identities canonical when the scenario imports this module during -m execution.
    from scripts.aevum_operator import main as entrypoint

    entrypoint()
