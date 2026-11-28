import json
from pathlib import Path

import pytest
from eth_abi import encode
from eth_hash.auto import keccak
from pydantic import ValidationError

from app.protocol.hashing import canonical_bytes, evidence_leaf, record_hash, verify_proof
from app.protocol.schemas import Amount, EvidenceRecord

FIXTURE = json.loads(
    (Path(__file__).parents[2] / "packages/shared/fixtures/hash-v1.json").read_text(
        encoding="utf-8"
    )
)


def unhex(value):
    return bytes.fromhex(value[2:])


def test_cross_language_unicode_and_merkle_vectors():
    for e in FIXTURE["evidence"]:
        record = EvidenceRecord.model_validate(e["record"])
        payload = record.model_dump()
        assert canonical_bytes(payload).decode("utf-8") == e["canonical"]
        assert record_hash(payload) == unhex(e["recordHash"])
        assert keccak(e["raw"].encode("utf-8")) == unhex(payload["contentHash"])
        leaf = evidence_leaf(record_hash(payload))
        assert leaf == unhex(e["leaf"])
        proof = [unhex(p) for p in e["proof"]]
        assert verify_proof(leaf, proof, unhex(FIXTURE["evidenceRoot"]))
        payload["summary"] += " "
        assert not verify_proof(
            evidence_leaf(record_hash(payload)), proof, unhex(FIXTURE["evidenceRoot"])
        )
    assert FIXTURE["singleEvidenceRoot"] == FIXTURE["evidence"][0]["leaf"]


def test_terms_exact_abi_widths():
    values = []
    for typ, value in zip(FIXTURE["termsTypes"], FIXTURE["terms"], strict=True):
        if typ.startswith("uint"):
            value = [int(v) for v in value] if typ.endswith("[]") else int(value)
        elif typ == "bytes32":
            value = unhex(value)
        values.append(value)
    assert keccak(keccak(encode(FIXTURE["termsTypes"], values))) == unhex(FIXTURE["termsLeaf"])


@pytest.mark.parametrize("value", ["-1", "1.0", "01", "1e3", 1, 0.1, str(2**256)])
def test_amounts_reject_unsafe_values(value):
    with pytest.raises(ValidationError):
        Amount(units=value)


def test_uint256_max():
    assert Amount(units=str(2**256 - 1)).units == str(2**256 - 1)


@pytest.mark.parametrize("value", [1, 1.1, {"amount": 1}, [float("nan")]])
def test_protocol_has_no_numeric_json_values(value):
    with pytest.raises(ValueError):
        canonical_bytes(value)


def test_acceptance_is_not_record_provenance():
    record = dict(FIXTURE["evidence"][0]["record"], verificationLevel="ACCEPTED")
    with pytest.raises(ValidationError):
        EvidenceRecord.model_validate(record)
