"""Fresh disposable local contracts only; explicit isolated executor test setup."""

import json
import secrets
import time
from pathlib import Path
from uuid import uuid4

from eth_abi import encode
from eth_account import Account
from eth_account.messages import encode_typed_data
from eth_hash.auto import keccak

from app.agreements.chain import activation_data, selector
from app.agreements.manifest import AGREEMENT_FIELDS, AgreementManifest, commitments
from app.settlement.chain import TERMS_TYPE
from app.settlement.executor import FEE_CAP, Executor, Journal, LocalRPC, Mandate


def wait_receipt(rpc, transaction_hash, attempts=100, pause=time.sleep):
    """Poll one sent hash. Pending is not a revert and never authorizes resend."""
    for _ in range(attempts):
        receipt = rpc("eth_getTransactionReceipt", [transaction_hash])
        if receipt:
            if int(receipt["status"], 16) != 1:
                raise RuntimeError("LOCAL_FIXTURE_REVERTED")
            return receipt
        pause(0.1)
    raise RuntimeError("LOCAL_FIXTURE_PENDING_NO_RESEND")


def prepare(url, journal_path, journal_factory=Journal):
    rpc = LocalRPC(url)
    if (
        int(rpc("eth_chainId", []), 16) != 31337
        or "anvil" not in rpc("web3_clientVersion", []).lower()
    ):
        raise RuntimeError("ISOLATED_ANVIL_REQUIRED")
    if Path(journal_path).exists():
        journal = journal_factory(journal_path)
        with journal.connection() as db:
            rows = db.execute(
                "SELECT document,signature FROM mandates WHERE id NOT IN "
                "(SELECT id FROM revocations)"
            ).fetchall()
            if len(rows) != 1 or db.execute("SELECT count(*) FROM executions").fetchone()[0]:
                raise RuntimeError("PRESERVE_EXISTING_EXECUTION_USE_READBACK_ONLY")
            mandate = Mandate.model_validate_json(rows[0]["document"])
            signature = rows[0]["signature"]
        executor = Executor(journal, rpc)
        executor.snapshot(mandate)
        receipts = []
        height = int(rpc("eth_blockNumber", []), 16)
        if height > 256:
            raise RuntimeError("FIXTURE_HISTORY_REVIEW_REQUIRED")
        for number in range(height + 1):
            block = rpc("eth_getBlockByNumber", [hex(number), False])
            receipts.extend(
                {"transactionHash": tx, "blockHash": block["hash"]} for tx in block["transactions"]
            )
        return executor, mandate, signature, receipts
    accounts = [a.lower() for a in rpc("eth_accounts", [])]
    deployer, client, resolver, executor = accounts[0], accounts[1], accounts[5], accounts[9]
    payees = sorted(accounts[2:5])
    receipts = []

    def send(sender, to=None, data="0x"):
        tx = {"from": sender, "data": data, "gas": hex(8_000_000)}
        if to:
            tx["to"] = to
        tx_hash = rpc("eth_sendTransaction", [tx])
        receipt = wait_receipt(rpc, tx_hash)
        receipts.append({"transactionHash": tx_hash, "blockHash": receipt["blockHash"]})
        return receipt

    def deploy(name, types=(), values=()):
        artifact = json.loads(
            (Path(__file__).parents[2] / "contracts/out" / f"{name}.sol/{name}.json").read_text()
        )
        return send(deployer, data=artifact["bytecode"]["object"] + encode(types, values).hex())[
            "contractAddress"
        ].lower()

    registry, token = deploy("AgreementRegistry"), deploy("MockToken")
    evidence = deploy("EvidenceRegistry", ["address", "address"], [registry, "0x" + "00" * 20])
    escrow = deploy(
        "MilestoneEscrow", ["address", "address", "address"], [token, registry, evidence]
    )
    now = int(rpc("eth_getBlockByNumber", ["latest", False])["timestamp"], 16)
    project_id, milestone_id = client + secrets.token_hex(12), "0x" + "ab" * 32
    milestone = {
        "milestoneId": milestone_id,
        "title": "Isolated executor fixture",
        "scope": "One bounded local claim; unrelated tranches stay funded.",
        "acceptanceCriteria": "Synthetic accepted tranche; no human acceptance claimed.",
        "token": token,
        "budget": "2000000",
        "submissionDeadline": str(now + 86400),
        "reviewSeconds": "3600",
        "challengeSeconds": "60",
        "resolutionSeconds": "3600",
        "allocations": [
            {"payee": payee, "amount": str(amount), "fallbackPayeeBps": "5000"}
            for payee, amount in zip(payees, [800000, 500000, 700000], strict=True)
        ],
    }
    manifest = AgreementManifest.model_validate(
        {
            "schemaVersion": "1",
            "chainId": "31337",
            "registry": registry,
            "escrow": escrow,
            "projectId": project_id,
            "version": "1",
            "prevHash": "0x" + "00" * 32,
            "client": client,
            "contributors": payees,
            "resolver": resolver,
            "title": "Disposable executor acceptance",
            "scope": milestone["scope"],
            "acceptanceCriteria": milestone["acceptanceCriteria"],
            "signDeadline": str(now + 7200),
            "milestones": [milestone],
        }
    )
    committed = commitments(manifest)
    typed = committed["typedData"]
    typed["types"]["EIP712Domain"] = [
        {"name": name, "type": kind}
        for name, kind in [
            ("name", "string"),
            ("version", "string"),
            ("chainId", "uint256"),
            ("verifyingContract", "address"),
        ]
    ]
    signable = encode_typed_data(full_message=typed)
    digest = keccak(b"\x19" + signable.version + signable.header + signable.body)
    types = [field["type"] for field in AGREEMENT_FIELDS]
    values = [
        bytes.fromhex(typed["message"][field["name"]][2:])
        if field["type"] == "bytes32"
        else int(typed["message"][field["name"]])
        for field in AGREEMENT_FIELDS
    ]
    contract_digest = rpc(
        "eth_call",
        [
            {
                "to": registry,
                "data": selector("agreementDigest((" + ",".join(types) + "))")
                + encode(["(" + ",".join(types) + ")"], [values]).hex(),
            },
            "latest",
        ],
    )
    if contract_digest != "0x" + digest.hex():
        raise RuntimeError("LOCAL_FIXTURE_DOMAIN_DIGEST_MISMATCH")
    signatures = []
    for account in [client, *payees, resolver]:
        signature = rpc("eth_signTypedData_v4", [account, json.dumps(typed)])
        if Account.recover_message(signable, signature=signature).lower() != account:
            raise RuntimeError("LOCAL_FIXTURE_SIGNATURE_DOMAIN_MISMATCH")
        signatures.append(signature)
    send(
        deployer,
        registry,
        activation_data(committed["typedData"], client, payees, resolver, signatures),
    )
    send(
        deployer,
        token,
        selector("transfer(address,uint256)")
        + encode(
            ["address", "uint256"],
            [client, 2_000_000],
        ).hex(),
    )
    send(
        client,
        token,
        selector("approve(address,uint256)")
        + encode(
            ["address", "uint256"],
            [escrow, 2_000_000],
        ).hex(),
    )
    terms = [
        bytes.fromhex(project_id[2:]),
        1,
        bytes.fromhex(milestone_id[2:]),
        token,
        2_000_000,
        now + 86400,
        3600,
        60,
        3600,
        payees,
        [800000, 500000, 700000],
        [5000, 5000, 5000],
    ]
    send(
        client,
        escrow,
        selector("fund(" + TERMS_TYPE + ",bytes32[])")
        + encode(
            [TERMS_TYPE, "bytes32[]"],
            [terms, []],
        ).hex(),
    )
    ids = [bytes.fromhex(project_id[2:]), bytes.fromhex(milestone_id[2:])]
    root = keccak(b"isolated synthetic evidence root")
    send(
        payees[0],
        evidence,
        selector("anchor(bytes32,bytes32,address,bytes32)")
        + encode(
            ["bytes32", "bytes32", "address", "bytes32"],
            [*ids, payees[0], root],
        ).hex(),
    )
    send(
        payees[0],
        escrow,
        selector("submit(bytes32,bytes32,bytes32)")
        + encode(
            ["bytes32", "bytes32", "bytes32"],
            [*ids, root],
        ).hex(),
    )
    send(
        client,
        escrow,
        selector("accept(bytes32,bytes32,address)")
        + encode(
            ["bytes32", "bytes32", "address"],
            [*ids, payees[0]],
        ).hex(),
    )
    rpc("evm_increaseTime", [60])
    rpc("evm_mine", [])
    rpc("anvil_setBalance", [executor, hex(FEE_CAP)])
    # No keys imported/generated/exported. Only this disposable node can sign.
    grant_now = int(time.time())
    mandate = Mandate.model_validate(
        {
            "mandateId": uuid4(),
            "idempotencyId": uuid4(),
            "authorizationNonce": "0x" + secrets.token_hex(32),
            "purpose": "GUILDFLOW_ISOLATED_LOCAL_CLAIM",
            "chainId": 31337,
            "genesisHash": rpc("eth_getBlockByNumber", ["0x0", False])["hash"],
            "principal": client,
            "client": client,
            "executor": executor,
            "registry": registry,
            "evidence": evidence,
            "escrow": escrow,
            "token": token,
            **{
                name + "CodeHash": "0x"
                + keccak(bytes.fromhex(rpc("eth_getCode", [address, "latest"])[2:])).hex()
                for name, address in [
                    ("registry", registry),
                    ("evidence", evidence),
                    ("escrow", escrow),
                    ("token", token),
                ]
            },
            "projectId": project_id,
            "milestoneId": milestone_id,
            "payee": payees[0],
            "agreementVersion": 1,
            "manifestHash": committed["manifestHash"],
            "termsHash": committed["terms"][0]["leaf"],
            "amount": 800000,
            "award": 800000,
            "maxSettlement": 2_000_000,
            "action": "claim",
            "issuedAt": grant_now,
            "expiresAt": grant_now + 7200,
            "maxGas": 300000,
            "maxGasPrice": 10_000_000_000,
            "cumulativeFeeBudget": FEE_CAP,
        }
    )
    journal = journal_factory(journal_path)
    signature = rpc("eth_sign", [client, "0x" + mandate.message().body.hex()])
    journal.register(mandate, signature)
    return Executor(journal, rpc), mandate, signature, receipts
