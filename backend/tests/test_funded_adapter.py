from types import SimpleNamespace

import pytest
from eth_hash.auto import keccak

from app.agreements.chain import RegistryRPC
from app.core.config import Settings
from app.core.errors import APIError
from app.settlement import chain

ADDRESS = "0x" + "11" * 20
EVIDENCE = "0x" + "22" * 20
REGISTRY = "0x" + "33" * 20
TOKEN = "0x" + "44" * 20
HASH = "0x" + keccak(b"\x60\x00").hex()


def project():
    return SimpleNamespace(
        chain_id=31337,
        registry_address=REGISTRY,
        registry_code_hash=HASH,
        escrow_address=ADDRESS,
        escrow_code_hash=HASH,
        evidence_address=EVIDENCE,
        evidence_code_hash=HASH,
        token_address=TOKEN,
        chain_project_id="0x" + "55" * 32,
    )


def test_deployment_adapter_binds_code_and_all_immutable_dependencies():
    rpc = RegistryRPC(Settings())
    p = project()
    rpc.rpc = lambda *_: "0x6000"

    def call(address, signature, *args):
        return [
            {"token()": TOKEN, "agreementRegistry()": REGISTRY, "evidenceRegistry()": EVIDENCE}[
                signature
            ]
        ]

    rpc.call = call
    chain.deployment(rpc, p, "0xa")
    p.escrow_code_hash = "0x" + "00" * 32
    with pytest.raises(APIError) as error:
        chain.deployment(rpc, p, "0xa")
    assert error.value.code == "SETTLEMENT_CODE_MISMATCH"
    p.escrow_code_hash = HASH
    rpc.call = lambda *args: [TOKEN]
    with pytest.raises(APIError) as error:
        chain.deployment(rpc, p, "0xa")
    assert error.value.code == "SETTLEMENT_BINDING_MISMATCH"


def test_missing_deployment_never_means_unfunded():
    rpc = RegistryRPC(Settings())
    p = project()
    rpc._contract = lambda *_: REGISTRY
    p.escrow_code_hash = None
    with pytest.raises(APIError) as error:
        chain.deployment(rpc, p, "latest")
    assert error.value.status == 503


def test_unconfirmed_funding_blocks_amendment_and_queries_are_block_pinned(monkeypatch):
    rpc = RegistryRPC(Settings())
    p = project()
    rpc.head = lambda: {"number": "0xb", "timestamp": "0x6b0ca800"}
    rpc.rpc = lambda *_: {"hash": "0x" + "ab" * 32}
    tags = []

    def funded(r, p, tag):
        tags.append(tag)
        return (
            {"0x" + "aa" * 32: {"version": "1", "termsHash": "0x" + "bb" * 32}}
            if tag == "0xb"
            else {}
        )

    monkeypatch.setattr(chain, "funded_at", funded)
    with pytest.raises(APIError) as error:
        chain.funded_snapshot(rpc, p)
    assert error.value.status == 409 and tags == ["0xb", "0xa"]
    monkeypatch.setattr(chain, "funded_at", lambda *args: {})
    assert chain.funded_snapshot(rpc, p)["milestones"] == {}


def test_settlement_solvency_and_conservation_are_read_from_confirmed_state(monkeypatch):
    rpc = RegistryRPC(Settings())
    p = project()
    rpc.head = lambda: {"number": "0xb"}
    rpc.rpc = lambda *_: {"hash": "0x" + "ab" * 32}
    monkeypatch.setattr(chain, "funded_at", lambda *args: {})
    monkeypatch.setattr(
        chain,
        "scalar",
        lambda rpc, address, method, *args, **kwargs: 4 if method == "balanceOf(address)" else 5,
    )
    with pytest.raises(APIError) as error:
        chain.settlement_snapshot(rpc, p)
    assert error.value.code == "INSOLVENT_ESCROW"
    monkeypatch.setattr(chain, "scalar", lambda *args, **kwargs: 0)
    result = chain.settlement_snapshot(rpc, p)
    assert result["confirmedBlock"] == 10 and result["summary"]["outstanding"] == "0"
