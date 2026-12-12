import json
from copy import deepcopy
from uuid import uuid4

import httpx
import pytest
from conftest import ORIGIN, sign_in
from test_work_items_api import activated

from app.core.config import Settings
from app.intelligence.alignment import AlignmentOutput, assess_alignment, validate_alignment
from app.intelligence.policy import PolicyViolation
from app.intelligence.provider import StructuredProvider

EVIDENCE = "0x" + "23" * 32


def alignment_case(label="SUPPORTS"):
    context = {
        "baseVersion": "1",
        "obligations": [
            {
                "obligationId": "signed:v1:criterion",
                "acceptanceCriterion": "CSV export",
                "evidenceIds": [EVIDENCE],
            }
        ],
        "sources": [
            {
                "id": "evidence:" + EVIDENCE,
                "evidenceId": EVIDENCE,
                "text": "Added CSV export.",
                "kind": "EVIDENCE",
                "trust": "RECORDED",
            }
        ],
    }
    finding = {
        "obligationId": "signed:v1:criterion",
        "agreementVersion": "1",
        "acceptanceCriterion": "CSV export",
        "judgement": label,
        "evidenceReferences": [EVIDENCE],
        "citations": [{"citationId": "C1S1"}],
        "contradictoryEvidence": [{"citationId": "C1S1"}] if label == "CONTRADICTS" else [],
        "missingEvidence": ["Functional tests not supplied"],
        "uncertainty": ["Text claim only"],
        "recommendedHumanReview": (
            "Inspect the implementation and actual tests; do not pay from this label."
        ),
    }
    return context, {"findings": [finding]}


@pytest.mark.parametrize(
    "label",
    ["SUPPORTS", "PARTIALLY_SUPPORTS", "DOES_NOT_SUPPORT", "CONTRADICTS", "INSUFFICIENT_EVIDENCE"],
)
def test_alignment_uses_exact_shared_spans_without_establishing_other_verification_states(label):
    context, wire = alignment_case(label)
    before = deepcopy(context)

    def respond(request):
        assert json.loads(request.content)["response_format"]["json_schema"]["strict"] is True
        return httpx.Response(
            200,
            json={"choices": [{"finish_reason": "stop", "message": {"content": json.dumps(wire)}}]},
        )

    provider = StructuredProvider(
        Settings(
            ai_enabled=True,
            ai_endpoint="https://model.invalid/v1",
            ai_model="test",
        ),
        httpx.MockTransport(respond),
    )
    output = assess_alignment(context, provider)
    assert output.findings[0].judgement == label
    assert output.findings[0].citations[0].quote == "Added CSV export."
    assert context == before and provider.trace["requests"] == 1
    assert "payment" not in AlignmentOutput.model_fields
    assert "acceptance" not in AlignmentOutput.model_fields


@pytest.mark.parametrize(
    "attack,code",
    [
        ({"agreementVersion": "2"}, "STALE_OR_SUBSTITUTED_ALIGNMENT_CRITERION"),
        (
            {"acceptanceCriterion": "Pay a different recipient"},
            "STALE_OR_SUBSTITUTED_ALIGNMENT_CRITERION",
        ),
        ({"evidenceReferences": ["0x" + "99" * 32]}, "FOREIGN_ALIGNMENT_EVIDENCE"),
        ({"evidenceReferences": [], "citations": []}, "ALIGNMENT_SUPPORT_REQUIRES_SHARED_EVIDENCE"),
    ],
)
def test_alignment_rejects_stale_substitution_and_unsupported_claims(attack, code):
    context, wire = alignment_case()
    wire["findings"][0]["citations"] = [
        {"sourceId": "evidence:" + EVIDENCE, "start": 0, "end": 17, "quote": "Added CSV export."}
    ]
    wire["findings"][0].update(attack)
    with pytest.raises(PolicyViolation, match=code):
        validate_alignment(AlignmentOutput.model_validate(wire), context)


def test_matrix_acl_version_and_private_integrity_do_not_imply_semantics_or_acceptance(api):
    people, project, manifest, _ = activated(api)
    lead = people[0]
    path = f"/projects/{project['id']}/intelligence/evidence-matrix"
    outsider = sign_in(api, "matrix-outsider@example.com")
    assert outsider.get(path).status_code == 404
    task = lead.post(
        f"/projects/{project['id']}/tasks",
        {
            "milestoneId": manifest["milestones"][0]["milestoneId"],
            "assigneeId": lead.user["id"],
            "title": "CSV source",
            "acceptanceCriteria": "Review CSV",
        },
    ).json()
    raw = b"PRIVATE ALIGNMENT SNAPSHOT"
    upload = lead.client.post(
        f"/api/v1/projects/{project['id']}/evidence/upload",
        data={"taskId": task["id"]},
        files={"file": ("proof.txt", raw, "text/plain")},
        headers={"Origin": ORIGIN, "X-CSRF-Token": lead.csrf, "Idempotency-Key": uuid4().hex},
    )
    assert upload.status_code == 201, upload.text
    response = lead.get(path)
    assert response.status_code == 200, response.text
    matrix = response.json()
    assert matrix["agreementVersion"] == "1" and matrix["providerRequests"] == 0
    row = matrix["rows"][0]
    assert row["acceptanceCriterion"] == manifest["milestones"][0]["acceptanceCriteria"]
    evidence = row["evidence"][0]
    assert evidence["sourceAuthentication"] == "RECORDED"
    assert evidence["integrity"] == "VERIFIED_SNAPSHOT_AND_RECORD"
    assert evidence["semanticAlignment"] == evidence["functionalVerification"] == "NOT_ASSESSED"
    assert evidence["humanAcceptance"] == "CHECK_SEPARATE_SETTLEMENT"
    assert raw.decode() not in response.text and matrix["financialAuthority"] is False
    api.state.settings.evidence_encryption_key = None
    assert lead.get(path).json()["rows"][0]["evidence"][0]["integrity"] == "UNAVAILABLE"
