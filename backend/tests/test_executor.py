"""Deterministic authorization/transport adversaries. No real wallets or model calls."""

import json
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from eth_abi import decode, encode
from eth_account import Account
from eth_account.messages import encode_defunct
from eth_hash.auto import keccak
from pydantic import ValidationError

from app.agreements.chain import selector
from app.settlement.chain import MILESTONE_TYPE, TRANCHE_TYPE
from app.settlement.executor import FEE_CAP, Denied, Executor, Journal, LocalRPC, Mandate

PRINCIPAL = Account.from_key((1).to_bytes(32))  # deliberately public synthetic fixture only
EXECUTOR, PAYEE, OTHER = ["0x" + f"{n:040x}" for n in [2, 3, 4]]
REGISTRY, EVIDENCE, ESCROW, TOKEN = ["0x" + f"{n:040x}" for n in [5, 6, 7, 8]]
RESOLVER = "0x" + f"{9:040x}"
HASH, GENESIS = "0x" + "aa" * 32, "0x" + "bb" * 32
CODE_HASH = "0x" + keccak(bytes.fromhex("6000")).hex()


def mandate():
    now = int(time.time())
    return Mandate(
        mandateId=uuid4(),
        idempotencyId=uuid4(),
        authorizationNonce="0x" + "01" * 32,
        purpose="GUILDFLOW_ISOLATED_LOCAL_CLAIM",
        chainId=31337,
        genesisHash=GENESIS,
        principal=PRINCIPAL.address.lower(),
        client=PRINCIPAL.address.lower(),
        executor=EXECUTOR,
        registry=REGISTRY,
        evidence=EVIDENCE,
        escrow=ESCROW,
        token=TOKEN,
        registryCodeHash=CODE_HASH,
        evidenceCodeHash=CODE_HASH,
        escrowCodeHash=CODE_HASH,
        tokenCodeHash=CODE_HASH,
        projectId=HASH,
        milestoneId=HASH,
        payee=PAYEE,
        agreementVersion=1,
        manifestHash=HASH,
        termsHash=HASH,
        amount=800000,
        award=800000,
        maxSettlement=2000000,
        action="claim",
        issuedAt=now - 1,
        expiresAt=now + 7199,
        maxGas=200000,
        maxGasPrice=10_000_000_000,
        cumulativeFeeBudget=FEE_CAP,
    )


def signed(m):
    return PRINCIPAL.sign_message(m.message()).signature.hex()


class Chain:
    def __init__(self, m):
        self.m, self.sent, self.actual = m, 0, None
        self.overrides, self.fail_send, self.receipt = {}, False, None

    def __call__(self, method, params):
        if method in self.overrides:
            value = self.overrides[method]
            if isinstance(value, Exception):
                raise value
            return value(params) if callable(value) else value
        m = self.m
        if method == "eth_chainId":
            return hex(31337)
        if method == "web3_clientVersion":
            return "anvil/fixture"
        if method == "eth_getBlockByNumber":
            return {
                "number": "0x5",
                "timestamp": hex(int(time.time())),
                "hash": GENESIS if params[0] == "0x0" else HASH,
                "transactions": [self.actual] if self.actual and params[1] else [],
            }
        if method == "eth_getCode":
            return "0x6000"
        if method == "eth_getBalance":
            return hex(FEE_CAP)
        if method == "eth_getTransactionCount":
            return "0x0"
        if method == "eth_gasPrice":
            return hex(1_000_000_000)
        if method == "eth_estimateGas":
            return hex(50000)
        if method == "eth_sendTransaction":
            self.sent += 1
            self.actual = {**params[0], "hash": HASH, "input": params[0]["data"]}
            if self.fail_send:
                raise Denied("RPC_UNAVAILABLE")
            return HASH
        if method == "eth_getTransactionByHash":
            return self.actual
        if method == "eth_getTransactionReceipt":
            return self.receipt
        if method == "eth_call":
            data, address = params[0]["data"], params[0]["to"]
            key = data[:10]
            bindings = {
                "token()": m.token,
                "agreementRegistry()": m.registry,
                "evidenceRegistry()": m.evidence,
            }
            for name, target in bindings.items():
                if key == selector(name):
                    return "0x" + encode(["address"], [target]).hex()
            if key == selector("decimals()"):
                result = 6
            elif key == selector("activeVersion(bytes32)"):
                result = 1
            elif key == selector("isContributor(bytes32,address)"):
                who = decode(["bytes32", "address"], bytes.fromhex(data[10:]))[1]
                return "0x" + encode(["bool"], [who in {PAYEE, OTHER}]).hex()
            elif key == selector("getVersion(bytes32,uint256)"):
                return "0x" + encode(["(bytes32,bytes32)"], [(bytes.fromhex(HASH[2:]),) * 2]).hex()
            elif key == selector("getMilestone(bytes32,bytes32)"):
                values = (
                    True,
                    1,
                    bytes.fromhex(HASH[2:]),
                    2000000,
                    int(time.time()) + 86400,
                    3600,
                    60,
                    3600,
                    m.client,
                    RESOLVER,
                    [PAYEE, OTHER],
                    2000000,
                    0,
                    0,
                )
                return "0x" + encode([MILESTONE_TYPE], [values]).hex()
            elif key == selector("getTranche(bytes32,bytes32,address)"):
                payee = decode(["bytes32", "bytes32", "address"], bytes.fromhex(data[10:]))[2]
                values = (
                    800000 if payee == PAYEE else 1200000,
                    5000,
                    3 if payee == PAYEE else 1,
                    bytes(32),
                    int(time.time()) - 100,
                    int(time.time()) - 61,
                    0,
                    0,
                    bytes(32),
                    bytes(32),
                    False,
                    0,
                    0,
                )
                return "0x" + encode([TRANCHE_TYPE], [values]).hex()
            elif key == selector("balanceOf(address)"):
                result = (
                    2000000 if decode(["address"], bytes.fromhex(data[10:]))[0] == ESCROW else 0
                )
            elif key in {selector("totalFunded()"), selector("totalOutstanding()")}:
                result = 2000000
            elif key in {selector("totalPaid()"), selector("totalRefunded()")}:
                result = 0
            elif address == ESCROW and key == selector("claim(bytes32,bytes32,address)"):
                return "0x"
            else:
                raise AssertionError("Unexpected fixture call")
            return "0x" + encode(["uint256"], [result]).hex()
        raise AssertionError("Unexpected fixture RPC method")


@pytest.fixture
def harness(tmp_path):
    m = mandate()
    journal = Journal(tmp_path / "executor.sqlite")
    journal.register(m, signed(m))
    chain = Chain(m)
    return Executor(journal, chain), m, chain


@pytest.mark.parametrize(
    "url",
    [
        "https://rpc-test.qday.info",
        "http://localhost:8550",
        "http://127.0.0.1:8550/?secret=x",
        "http://user@127.0.0.1:8550",
    ],
)
def test_only_literal_loopback_allowed(url):
    with pytest.raises(Denied, match="LOOPBACK"):
        LocalRPC(url)


@pytest.mark.parametrize(
    "changes",
    [
        {"chainId": 44005},
        {"action": "applyTimeout"},
        {"maximumReplacements": 1},
        {"maximumOriginalExecutions": 2},
        {"amount": 2000001},
        {"maxSettlement": 2000001},
        {"cumulativeFeeBudget": FEE_CAP + 1},
        {"expiresAt": int(time.time()) + 8000},
        {"award": 800001},
        {"arbitraryCalldata": "0x1234"},
        {"executor": PRINCIPAL.address.lower()},
        {"amount": True},
    ],
)
def test_closed_mandate_schema(changes):
    with pytest.raises(ValidationError):
        Mandate.model_validate({**mandate().model_dump(), **changes})


def test_signature_substitution_nonce_replay_and_append_only_history(harness):
    executor, m, _ = harness
    journal = executor.journal
    with pytest.raises(Denied, match="INVALID_PRINCIPAL_SIGNATURE"):
        journal.register(m.model_copy(update={"payee": OTHER}), signed(m))
    changed = m.model_copy(update={"payee": OTHER})
    with pytest.raises(Denied, match="MANDATE_SUBSTITUTION"):
        journal.register(changed, signed(changed))
    replay = m.model_copy(update={"mandateId": uuid4(), "idempotencyId": uuid4()})
    with pytest.raises(Denied, match="AUTHORIZATION_REPLAY"):
        journal.register(replay, signed(replay))
    with journal.connection() as db:
        for table in ["mandates", "events"]:
            for verb in [f"DELETE FROM {table}", f"UPDATE {table} SET rowid=rowid"]:
                with pytest.raises(sqlite3.IntegrityError, match="append-only"):
                    db.execute(verb)


@pytest.mark.parametrize(
    "method,value,code",
    [
        ("eth_chainId", "0xabe5", "WRONG_CHAIN"),
        ("web3_clientVersion", "geth", "ANVIL_REQUIRED"),
        ("eth_getCode", "0x6001", "CONTRACT_IDENTITY_CHANGED"),
        ("eth_getBalance", hex(FEE_CAP + 1), "GAS_ONLY_BALANCE_BOUND"),
        ("eth_getBalance", "0x0", "GAS_ONLY_BALANCE_BOUND"),
        ("eth_gasPrice", hex(11_000_000_000), "GAS_PRICE_BOUND"),
        ("eth_estimateGas", hex(300000), "GAS_BUDGET_BOUND"),
        ("eth_estimateGas", Denied("RPC_REJECTED"), "RPC_REJECTED"),
        ("eth_call", Denied("RPC_UNAVAILABLE"), "RPC_UNAVAILABLE"),
    ],
)
def test_preflight_adversaries_never_send(harness, method, value, code):
    executor, m, chain = harness
    chain.overrides[method] = value
    with pytest.raises(Denied, match=code):
        executor.execute(m.mandateId)
    assert chain.sent == 0


def test_revocation_requires_principal_and_blocks_send(harness):
    executor, m, chain = harness
    other = Account.from_key((2).to_bytes(32))
    message = encode_defunct(text="GuildFlow Local Revoke v1\n" + str(m.mandateId))
    with pytest.raises(Denied, match="INVALID_REVOCATION"):
        executor.journal.revoke(m.mandateId, other.sign_message(message).signature.hex())
    executor.journal.revoke(m.mandateId, PRINCIPAL.sign_message(message).signature.hex())
    with pytest.raises(Denied, match="MANDATE_REVOKED"):
        executor.execute(m.mandateId)
    assert chain.sent == 0


def test_pending_duplicate_restart_and_concurrent_requests_send_once(harness):
    executor, m, chain = harness
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: executor.execute(m.mandateId), range(4)))
    assert all(r["state"] == "PENDING" for r in results)
    assert chain.sent == 1
    restarted = Executor(Journal(executor.journal.path), chain)
    assert restarted.execute(m.mandateId)["state"] == "PENDING"
    assert chain.sent == 1
    with executor.journal.connection() as db:
        assert db.execute("SELECT count(*) FROM executions").fetchone()[0] == 1
        row = db.execute("SELECT tx FROM executions").fetchone()
        tx = json.loads(row[0])
        assert tx["value"] == "0x0" and tx["to"] == ESCROW
        assert tx["data"].startswith(selector("claim(bytes32,bytes32,address)"))


def test_uncertain_send_recovers_exact_nonce_without_retry(harness):
    executor, m, chain = harness
    chain.fail_send = True
    result = executor.execute(m.mandateId)
    assert result["state"] == "PENDING" and result["transactionHash"] == HASH
    assert chain.sent == 1
    chain.actual["input"] = "0x1234"
    result = executor.reconcile(m.mandateId)
    assert result["state"] == "CONFLICT"
    assert chain.sent == 1


def test_unavailable_receipt_never_becomes_confirmation(harness):
    executor, m, chain = harness
    executor.execute(m.mandateId)
    chain.overrides["eth_getTransactionReceipt"] = Denied("RPC_UNAVAILABLE")
    assert executor.reconcile(m.mandateId)["state"] == "UNAVAILABLE"
    assert chain.sent == 1


@pytest.mark.parametrize(
    "changes,code",
    [
        ({"genesisHash": "0x" + "cc" * 32}, "CHAIN_IDENTITY_CHANGED"),
        ({"registry": OTHER}, "CONSTRUCTOR_BINDING_CHANGED"),
        ({"token": OTHER}, "CONSTRUCTOR_BINDING_CHANGED"),
        ({"agreementVersion": 2}, "SIGNED_TERMS_CHANGED"),
        ({"manifestHash": "0x" + "cc" * 32}, "SIGNED_TERMS_CHANGED"),
        ({"termsHash": "0x" + "cc" * 32}, "SIGNED_TERMS_CHANGED"),
        ({"payee": OTHER}, "TRANCHE_SUBSTITUTION"),
        ({"amount": 700000, "award": 700000}, "TRANCHE_SUBSTITUTION"),
        ({"award": 700000}, "CLAIM_NOT_ELIGIBLE"),
        ({"cumulativeFeeBudget": 1}, "GAS_BUDGET_BOUND"),
    ],
)
def test_signed_but_ineligible_or_substituted_terms_fail_closed(tmp_path, changes, code):
    original = mandate()
    modified = Mandate.model_validate({**original.model_dump(), **changes})
    journal = Journal(tmp_path / "denied.sqlite")
    journal.register(modified, signed(modified))
    chain = Chain(original)
    with pytest.raises(Denied, match=code):
        Executor(journal, chain).execute(modified.mandateId)
    assert chain.sent == 0


@pytest.mark.parametrize("future", [False, True])
def test_expiry_and_not_yet_valid_boundaries(tmp_path, future):
    original = mandate()
    now = int(time.time())
    changes = (
        {"issuedAt": now + 60, "expiresAt": now + 7200}
        if future
        else {
            "issuedAt": now - 7200,
            "expiresAt": now,
        }
    )
    modified = Mandate.model_validate({**original.model_dump(), **changes})
    journal = Journal(tmp_path / "time.sqlite")
    journal.register(modified, signed(modified))
    chain = Chain(original)
    with pytest.raises(Denied, match="MANDATE_EXPIRED_OR_NOT_YET_VALID"):
        Executor(journal, chain).execute(modified.mandateId)
    assert chain.sent == 0


def test_nonce_race_and_second_authorization_cannot_broadcast_again(harness):
    executor, m, chain = harness
    chain.overrides["eth_getTransactionCount"] = lambda params: (
        "0x1" if params[1] == "pending" else "0x0"
    )
    with pytest.raises(Denied, match="PENDING_NONCE_CONFLICT"):
        executor.execute(m.mandateId)
    assert chain.sent == 0
    del chain.overrides["eth_getTransactionCount"]
    executor.execute(m.mandateId)
    second = m.model_copy(update={"mandateId": uuid4(), "authorizationNonce": "0x" + "22" * 32})
    executor.journal.register(second, signed(second))
    with pytest.raises(Denied, match="EXECUTION_REPLAY_OR_NONCE_CONFLICT"):
        executor.execute(second.mandateId)
    assert chain.sent == 1


def test_stale_block_and_malformed_identity_never_send(harness):
    executor, m, chain = harness
    base = chain("eth_getBlockByNumber", ["latest", False])
    stale = {**base, "timestamp": hex(int(time.time()) - 301)}
    chain.overrides["eth_getBlockByNumber"] = lambda params: (
        {**base, "hash": GENESIS} if params[0] == "0x0" else stale
    )
    with pytest.raises(Denied, match="STALE_CHAIN_TIME"):
        executor.execute(m.mandateId)
    assert chain.sent == 0


@pytest.mark.parametrize("party", [OTHER, RESOLVER])
def test_gas_executor_cannot_be_another_contributor_or_resolver(tmp_path, party):
    original = mandate()
    modified = original.model_copy(update={"executor": party})
    journal = Journal(tmp_path / "separate-identity.sqlite")
    journal.register(modified, signed(modified))
    chain = Chain(original)
    with pytest.raises(Denied, match="EXECUTOR_MUST_BE_SEPARATE_IDENTITY"):
        Executor(journal, chain).execute(modified.mandateId)
    assert chain.sent == 0
