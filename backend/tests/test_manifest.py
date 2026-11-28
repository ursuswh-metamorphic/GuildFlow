import copy
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.agreements.manifest import AgreementManifest, commitments, project_identifier
from app.auth.crypto import recover_typed, typed_digest
from app.protocol.hashing import verify_proof


def fixture():
    return json.loads(
        (Path(__file__).parents[2] / "packages/shared/fixtures/agreement-v1.json").read_text(
            encoding="utf-8"
        )
    )


def test_shared_unicode_manifest_merkle_and_eip712_vectors():
    f = fixture()
    result = commitments(AgreementManifest.model_validate(f["manifest"]))
    for key in ["canonical", "manifestHash", "termsRoot", "partiesHash", "typedData", "terms"]:
        assert result[key] == f[key]
    assert typed_digest(result["typedData"]) == f["typedDigest"]
    for signer, signature in zip(f["orderedSigners"], f["orderedSignatures"], strict=True):
        assert recover_typed(result["typedData"], signature) == signer
    for term in result["terms"]:
        assert verify_proof(
            bytes.fromhex(term["leaf"][2:]),
            [bytes.fromhex(p[2:]) for p in term["proof"]],
            bytes.fromhex(result["termsRoot"][2:]),
        )


@pytest.mark.parametrize(
    "mutation",
    [
        "numeric",
        "float",
        "leading_zero",
        "overflow",
        "duplicate_party",
        "contract_namespace",
        "unsorted_parties",
        "duplicate_milestone",
        "unsorted_milestones",
        "budget",
        "zero_amount",
        "fallback",
        "review_zero",
        "challenge_bound",
        "resolution_bound",
        "deadline_width",
        "outsider_payee",
        "duplicate_payee",
        "unknown_field",
        "wrong_previous_hash",
    ],
)
def test_adversarial_manifest_validation(mutation):
    value = copy.deepcopy(fixture()["manifest"])
    milestone = value["milestones"][0]
    if mutation == "numeric":
        value["version"] = 1
    elif mutation == "float":
        milestone["budget"] = 180.0
    elif mutation == "leading_zero":
        milestone["budget"] = "0180000000"
    elif mutation == "overflow":
        milestone["budget"] = str(2**256)
    elif mutation == "duplicate_party":
        value["resolver"] = value["client"]
    elif mutation == "contract_namespace":
        value["projectId"] = "0x" + "ff" * 32
    elif mutation == "unsorted_parties":
        value["contributors"].reverse()
    elif mutation == "duplicate_milestone":
        value["milestones"][1]["milestoneId"] = milestone["milestoneId"]
    elif mutation == "unsorted_milestones":
        value["milestones"].reverse()
    elif mutation == "budget":
        milestone["budget"] = "1"
    elif mutation == "zero_amount":
        milestone["allocations"][0]["amount"] = "0"
    elif mutation == "fallback":
        milestone["allocations"][0]["fallbackPayeeBps"] = "10001"
    elif mutation == "review_zero":
        milestone["reviewSeconds"] = "0"
    elif mutation == "challenge_bound":
        milestone["challengeSeconds"] = str(30 * 86400 + 1)
    elif mutation == "resolution_bound":
        milestone["resolutionSeconds"] = str(90 * 86400 + 1)
    elif mutation == "deadline_width":
        milestone["submissionDeadline"] = str(2**64)
    elif mutation == "outsider_payee":
        milestone["allocations"][-1]["payee"] = "0x" + "ff" * 20
    elif mutation == "duplicate_payee":
        milestone["allocations"][1]["payee"] = milestone["allocations"][0]["payee"]
    elif mutation == "unknown_field":
        value["privateKey"] = "not-a-supported-field"
    elif mutation == "wrong_previous_hash":
        value["prevHash"] = "0x" + "aa" * 32
    with pytest.raises(ValidationError):
        AgreementManifest.model_validate(value)


def test_identifier_nonce_width():
    client = fixture()["manifest"]["client"]
    assert project_identifier(client, bytes(12)) == client + "00" * 12
    with pytest.raises(ValueError):
        project_identifier(client, bytes(32))
