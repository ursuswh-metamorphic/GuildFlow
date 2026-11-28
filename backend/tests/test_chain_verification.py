from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from eth_abi import encode

from app.agreements.chain import ACTIVATE_SIGNATURE, ACTIVATION_EVENT, RegistryRPC, selector
from app.core.config import Settings
from app.core.errors import APIError

HASH = "0x" + "ab" * 32
BLOCK = "0x" + "cd" * 32
REGISTRY = "0x" + "44" * 20


def case():
    project = SimpleNamespace(
        chain_id=31337,
        registry_address=REGISTRY,
        registry_code_hash="0x" + "11" * 32,
        chain_project_id="0x" + "22" * 32,
    )
    candidate = SimpleNamespace(
        version=1,
        manifest_hash="0x" + "33" * 32,
        terms_root="0x" + "55" * 32,
        parties_hash="0x" + "66" * 32,
    )
    receipt = {
        "transactionHash": HASH,
        "to": REGISTRY,
        "status": "0x1",
        "blockNumber": "0xa",
        "blockHash": BLOCK,
        "logs": [
            {
                "address": REGISTRY,
                "topics": [ACTIVATION_EVENT, project.chain_project_id, "0x" + "00" * 31 + "01"],
                "data": "0x"
                + encode(
                    ["bytes32"] * 3,
                    [
                        bytes.fromhex(candidate.manifest_hash[2:]),
                        bytes.fromhex(candidate.terms_root[2:]),
                        bytes.fromhex(candidate.parties_hash[2:]),
                    ],
                ).hex(),
            }
        ],
    }
    rpc = RegistryRPC(Settings())
    rpc.head = lambda: {"number": "0xb"}
    rpc._contract = lambda *_: REGISTRY
    rpc.snapshot = lambda *_, **__: {"version": 1, "blockNumber": 11}
    rpc.call = lambda *_, **__: (
        bytes.fromhex(candidate.manifest_hash[2:]),
        bytes.fromhex(candidate.terms_root[2:]),
    )
    tx = {"hash": HASH, "to": REGISTRY, "input": selector(ACTIVATE_SIGNATURE)}

    def respond(method, params):
        return {
            "eth_getTransactionReceipt": receipt,
            "eth_getBlockByNumber": {"hash": BLOCK},
            "eth_getTransactionByHash": tx,
        }[method]

    rpc.rpc = respond
    return rpc, project, candidate, receipt, tx


def test_valid_receipt_requires_matching_event_and_pinned_state():
    rpc, project, candidate, _, _ = case()
    verified = rpc.confirmation(project, candidate, HASH)
    assert verified["blockNumber"] == 10 and verified["blockHash"] == BLOCK


@pytest.mark.parametrize(
    "attack",
    [
        "reverted",
        "wrong_contract",
        "wrong_hash",
        "wrong_event_address",
        "wrong_project",
        "wrong_version",
        "wrong_commitment",
        "removed_log",
        "wrong_selector",
        "reorg",
        "wrong_state",
    ],
)
def test_adversarial_receipts_never_confirm(attack):
    rpc, project, candidate, receipt, tx = case()
    if attack == "reverted":
        receipt["status"] = "0x0"
    elif attack == "wrong_contract":
        receipt["to"] = "0x" + "ff" * 20
    elif attack == "wrong_hash":
        receipt["transactionHash"] = "0x" + "ee" * 32
    elif attack == "wrong_event_address":
        receipt["logs"][0]["address"] = "0x" + "ff" * 20
    elif attack == "wrong_project":
        receipt["logs"][0]["topics"][1] = "0x" + "ee" * 32
    elif attack == "wrong_version":
        receipt["logs"][0]["topics"][2] = "0x" + "00" * 31 + "02"
    elif attack == "wrong_commitment":
        receipt["logs"][0]["data"] = "0x" + "00" * 96
    elif attack == "removed_log":
        receipt["logs"][0]["removed"] = True
    elif attack == "wrong_selector":
        tx["input"] = "0xdeadbeef"
    elif attack == "reorg":
        receipt["blockHash"] = "0x" + "ee" * 32
    elif attack == "wrong_state":
        rpc.call = lambda *_, **__: (bytes(32), bytes(32))
    with pytest.raises(APIError):
        rpc.confirmation(project, candidate, HASH)


def test_pending_and_insufficient_confirmations_are_not_success():
    rpc, project, candidate, receipt, _ = case()
    rpc.head = lambda: {"number": "0xa"}
    assert rpc.confirmation(project, candidate, HASH) is None
    rpc.rpc = lambda *args: None
    assert rpc.confirmation(project, candidate, HASH) is None


def test_registry_substitution_stale_rpc_and_write_methods_fail_closed():
    rpc = RegistryRPC(Settings())
    with pytest.raises(APIError) as error:
        rpc.rpc("eth_sendTransaction", [{}])
    assert error.value.code == "RPC_METHOD_FORBIDDEN"
    rpc.rpc = lambda method, _: "0x1" if method == "eth_chainId" else None
    with pytest.raises(APIError) as error:
        rpc.head()
    assert error.value.code == "WRONG_RPC_CHAIN"
    rpc.rpc = lambda method, _: (
        "0x7a69"
        if method == "eth_chainId"
        else {"timestamp": hex(int(datetime.now(UTC).timestamp()) - 1000)}
    )
    with pytest.raises(APIError) as error:
        rpc.head()
    assert error.value.code == "RPC_STALE"
    rpc.rpc = lambda *_: "0x6000"
    project = SimpleNamespace(
        chain_id=31337, registry_address=REGISTRY, registry_code_hash="0x" + "00" * 32
    )
    with pytest.raises(APIError) as error:
        rpc._contract(project, "latest")
    assert error.value.code == "REGISTRY_CODE_MISMATCH"


@pytest.mark.parametrize("response", [{"timestamp": None}, {"timestamp": "not-hex"}, []])
def test_malformed_chain_headers_are_unavailable_not_confirmed(response):
    rpc = RegistryRPC(Settings())
    rpc.rpc = lambda method, _: "0x7a69" if method == "eth_chainId" else response
    with pytest.raises(APIError) as error:
        rpc.head()
    assert error.value.status == 503


def test_malformed_receipt_is_redacted_and_cannot_confirm():
    rpc, project, candidate, receipt, _ = case()
    receipt["blockNumber"] = "untrusted-not-a-number"
    with pytest.raises(APIError) as error:
        rpc.confirmation(project, candidate, HASH)
    assert error.value.code == "INVALID_CHAIN_RESPONSE" and error.value.status == 503
