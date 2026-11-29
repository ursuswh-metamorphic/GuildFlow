"""Explicit transport adversaries for the local owner operator; no public broadcasts."""

import json

import pytest
from eth_account import Account

from scripts.aevum_operator import RPC, Run, UnlockMismatch, runtime_matches, unlock_keyfile
from scripts.aevum_scenario import MID, checked_transaction, encoded_action


def operator():
    run = Run.__new__(Run)
    run.local, run.chain_id, run.url = False, 44005, RPC
    key = Account.create()
    run.accounts = {"deployer": key}
    run.addresses = {"deployer": key.address.lower()}
    run.report = {"transactions": {}, "steps": {}}
    run.save = lambda *args: None
    run.progress = lambda message: None
    return run


def test_runtime_normalizes_only_declared_immutable_slots():
    artifact = {
        "deployedBytecode": {
            "object": "0x11223344",
            "immutableReferences": {"1": [{"start": 1, "length": 1}]},
        }
    }
    assert runtime_matches(artifact, "0x11aa3344")
    assert not runtime_matches(artifact, "0xffaa3344")
    assert not runtime_matches(artifact, "0x11aa33")


def test_wrong_chain_blocks_operator():
    run = operator()
    run.rpc = lambda *args: "0x1"
    with pytest.raises(RuntimeError, match="WRONG_CHAIN"):
        run.check_chain()


def test_cheat_methods_never_reach_public_transport():
    run = operator()
    with pytest.raises(RuntimeError, match="NO_PUBLIC_CHEAT"):
        Run.rpc(run, "anvil_setBalance", [])


@pytest.mark.parametrize(
    "price,estimate,error",
    [
        (6_000_000_000, 21000, "GAS_POLICY"),
        (1_000_000_000, 9_000_000, "GAS_POLICY"),
    ],
)
def test_gas_limits_fail_before_signing_or_sending(price, estimate, error):
    run = operator()
    calls = []

    def rpc(method, params):
        calls.append(method)
        return {
            "eth_chainId": "0xabe5",
            "eth_getTransactionCount": "0x0",
            "eth_estimateGas": hex(estimate),
            "eth_gasPrice": hex(price),
        }[method]

    run.rpc = rpc
    with pytest.raises(RuntimeError, match=error):
        run.send("test", "deployer", "0x" + "11" * 20)
    assert "eth_sendRawTransaction" not in calls
    assert not run.report["transactions"]


def test_ambiguous_submission_persists_hash_and_resumes_without_duplicate_broadcast():
    run = operator()
    target = "0x" + "11" * 20
    saved, broadcasts = [], []
    known = False
    run.save = lambda *args: saved.append(json.dumps(run.report))

    def rpc(method, params):
        if method == "eth_chainId":
            return "0xabe5"
        if method == "eth_getTransactionCount":
            return "0x0"
        if method == "eth_estimateGas":
            return hex(21000)
        if method == "eth_gasPrice":
            return hex(10**9)
        if method == "eth_getBalance":
            return hex(10**18)
        entry = run.report["transactions"]["test"]
        unsigned = entry["unsigned"]
        if method == "eth_getTransactionByHash":
            if not known:
                return None
            return {
                "from": unsigned["from"],
                "to": target,
                "input": "0x",
                "value": "0x0",
                "nonce": "0x0",
                "chainId": "0xabe5",
                "gas": hex(unsigned["gas"]),
                "gasPrice": hex(unsigned["gasPrice"]),
            }
        if method == "eth_sendRawTransaction":
            broadcasts.append(params[0])
            assert entry["txHash"] in saved[-1]
            raise RuntimeError("SIMULATED_DISCONNECT_AFTER_ACCEPTANCE")
        if method == "eth_getTransactionReceipt":
            return {
                "status": "0x1",
                "transactionHash": entry["txHash"],
                "blockNumber": "0xa",
                "blockHash": "0x" + "ab" * 32,
            }
        if method == "eth_getBlockByNumber":
            return {"hash": "0x" + "ab" * 32}
        if method == "eth_blockNumber":
            return "0xb"
        raise AssertionError(method)

    run.rpc = rpc
    with pytest.raises(RuntimeError, match="SIMULATED_DISCONNECT"):
        run.send("test", "deployer", target)
    known = True
    run.send("test", "deployer", target)
    assert len(broadcasts) == 1
    assert run.report["transactions"]["test"]["status"] == "CONFIRMED"
    assert run.accounts["deployer"].key.hex() not in json.dumps(run.report)
    with pytest.raises(RuntimeError, match="JOURNAL_ACTION_CHANGED"):
        run.send("test", "deployer", "0x" + "22" * 20)


def test_changed_receipt_block_never_confirms():
    run = operator()
    digest = "0x" + "ab" * 32
    unsigned = {
        "from": run.addresses["deployer"],
        "data": "0x",
        "value": 0,
        "nonce": 0,
        "gas": 21000,
        "gasPrice": 10**9,
    }

    def rpc(method, params):
        return {
            "eth_getTransactionReceipt": {
                "status": "0x1",
                "transactionHash": digest,
                "blockNumber": "0xa",
                "blockHash": "0x" + "ab" * 32,
            },
            "eth_getTransactionByHash": {
                "from": unsigned["from"],
                "to": None,
                "input": "0x",
                "value": "0x0",
                "nonce": "0x0",
                "chainId": "0xabe5",
                "gas": hex(unsigned["gas"]),
                "gasPrice": hex(unsigned["gasPrice"]),
            },
            "eth_getBlockByNumber": {"hash": "0x" + "cd" * 32},
        }[method]

    run.rpc = rpc
    with pytest.raises(RuntimeError, match="RECEIPT_REORGED"):
        run.receipt(digest, unsigned)


@pytest.mark.parametrize(
    "field,value",
    [
        ("chainId", 1),
        ("expectedFrom", "0x" + "99" * 20),
        ("value", "1"),
        ("to", "0x" + "99" * 20),
        ("data", "0x"),
    ],
)
def test_api_calldata_substitution_cannot_reach_signer(field, value):
    run = operator()
    run.addresses["client"] = "0x" + "11" * 20
    run.token = "0x" + "22" * 20
    run.report["deployment"] = {"MilestoneEscrow": {"address": "0x" + "33" * 20}}
    pid = "0x" + "ab" * 32
    body = {"action": "APPROVE_TOKEN", "milestoneId": MID}
    to, data = encoded_action(run, pid, "client", body, {}, {})
    tx = {
        "chainId": 44005,
        "expectedFrom": run.addresses["client"],
        "value": "0",
        "to": to,
        "data": data,
    }
    checked_transaction(run, pid, "client", body, {}, {}, tx)
    tx[field] = value
    with pytest.raises(RuntimeError, match="MISMATCH"):
        checked_transaction(run, pid, "client", body, {}, {}, tx)


@pytest.mark.parametrize("exhausted,expected", [(True, "TOTAL_FEE_CAP"), (False, "INSUFFICIENT")])
def test_cumulative_fee_cap_and_insufficient_balance_block_broadcast(exhausted, expected):
    run = operator()
    if exhausted:
        run.report["transactions"]["previous"] = {
            "unsigned": {"gas": 50_000_000, "gasPrice": 10**9}
        }
    calls = []

    def rpc(method, params):
        calls.append(method)
        return {
            "eth_chainId": "0xabe5",
            "eth_getTransactionCount": "0x0",
            "eth_estimateGas": hex(21000),
            "eth_gasPrice": hex(10**9),
            "eth_getBalance": "0x0",
        }[method]

    run.rpc = rpc
    with pytest.raises(RuntimeError, match=expected):
        run.send("test", "deployer", "0x" + "11" * 20)
    assert "eth_sendRawTransaction" not in calls


def test_foundry_shaped_v3_without_address_unlocks_and_wrong_password_preserves_file(tmp_path):
    account = Account.create()  # synthetic unit fixture; never a user/Aevum wallet
    encrypted = Account.encrypt(
        account.key, "synthetic-fixture-only", kdf="scrypt", iterations=8192
    )
    encrypted.pop("address", None)
    path = tmp_path / "synthetic-v3"
    path.write_text(json.dumps(encrypted), encoding="utf-8")
    original = path.read_bytes()
    assert encrypted["crypto"]["kdfparams"]["n"] == 8192
    assert (
        unlock_keyfile(path, account.address.lower(), "synthetic-fixture-only").address
        == account.address
    )
    with pytest.raises(UnlockMismatch, match="KEYSTORE_PASSWORD_MISMATCH"):
        unlock_keyfile(path, account.address.lower(), "incorrect-fixture-password")
    with pytest.raises(RuntimeError, match="KEYSTORE_ADDRESS_MISMATCH"):
        unlock_keyfile(path, "0x" + "11" * 20, "synthetic-fixture-only")
    assert path.read_bytes() == original
