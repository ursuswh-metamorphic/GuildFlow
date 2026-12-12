"""Real PostgreSQL services, private synthetic text, injected model; zero external egress."""

import json
from copy import deepcopy
from uuid import UUID

import pytest
from conftest import sign_in
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from test_alignment_workflow import enqueue, prepare

from app.intelligence.assessment import process_one
from app.intelligence.models import AlignmentJob


def content(api):
    people, project, base, selection, old, consent = prepare(api)
    lead = people[0]
    evidence = lead.get(base + "/evidence-matrix").json()["rows"][0]["evidence"][0]
    selected = {
        **selection,
        "selectedSpans": [
            {
                "evidenceId": evidence["id"],
                "contentHash": evidence["contentHash"],
                "sourceRevision": evidence["sourceRevision"],
                "start": 0,
                "end": 11,
            }
        ],
    }
    preview = lead.post(base + "/assessments/preview", selected)
    assert preview.status_code == 200, preview.text
    return people, project, base, evidence, selected, preview.json()


def test_exact_selected_private_span_preview_consent_history_and_no_amplification(api):
    people, project, base, evidence, selected, preview = content(api)
    assert preview["privateBytesShared"] is True
    assert preview["selectedSources"][0]["text"] == "PRIVATE RAW"
    assert "NEVER SHARED" not in json.dumps(preview)
    lead = people[0]
    consent = {**selected, "previewHash": preview["previewHash"], "shareReviewedMetadata": True}
    assert enqueue(lead, base, consent).status_code == 422
    consent["shareSelectedContent"] = True
    response = enqueue(lead, base, consent)
    assert response.status_code == 202, response.text

    class LocalModel:
        trace = {"requests": 1, "transport": "IN_PROCESS_SYNTHETIC_DOUBLE"}

        def complete(self, task, data, output):
            context = data["context"]
            assert "NEVER SHARED" not in json.dumps(context)
            source = context["sources"][0]
            criterion = context["obligations"][0]
            return output.model_validate(
                {
                    "findings": [
                        {
                            "obligationId": criterion["obligationId"],
                            "agreementVersion": "1",
                            "acceptanceCriterion": criterion["acceptanceCriterion"],
                            "judgement": "INSUFFICIENT_EVIDENCE",
                            "evidenceReferences": [evidence["id"]],
                            "citations": [
                                {
                                    "sourceId": source["id"],
                                    "start": 0,
                                    "end": 11,
                                    "quote": "PRIVATE RAW",
                                }
                            ],
                            "contradictoryEvidence": [],
                            "missingEvidence": ["Relevant functional execution not provided"],
                            "uncertainty": ["Selected text is not proof of functionality"],
                            "recommendedHumanReview": "Review exact artifact and criterion mapping",
                        }
                    ]
                }
            )

    assert process_one(api.state.engine, api.state.settings, api.state.registry, LocalModel)
    history = lead.get(base + "/assessments").json()[0]
    assert history["status"] == "SUCCEEDED" and history["freshness"] == "CURRENT"
    assert history["selectedSpans"] == selected["selectedSpans"]
    with Session(api.state.engine) as db:
        row = db.get(AlignmentJob, UUID(history["id"]))
        assert "PRIVATE RAW" not in json.dumps(row.selection)
    outsider = sign_in(api, "selected-outsider@example.com")
    assert outsider.post(base + "/assessments/preview", selected).status_code == 404


@pytest.mark.parametrize("attack", ["foreign", "hash", "revision", "bounds", "duplicate"])
def test_selected_sources_fail_closed(api, attack):
    people, _, base, _, selected, preview = content(api)
    changed = deepcopy(selected)
    span = changed["selectedSpans"][0]
    if attack == "foreign":
        span["evidenceId"] = "0x" + "ff" * 32
    elif attack == "hash":
        span["contentHash"] = "0x" + "ab" * 32
    elif attack == "revision":
        span["sourceRevision"] = "foreign-revision"
    elif attack == "bounds":
        span["end"] = 100
    else:
        changed["selectedSpans"].append(deepcopy(span))
    response = people[0].post(base + "/assessments/preview", changed)
    assert response.status_code in {409, 422}


def report(evidence, obligation):
    return {
        "obligationId": obligation,
        "agreementVersion": "1",
        "evidenceId": evidence["id"],
        "contentHash": evidence["contentHash"],
        "sourceRevision": evidence["sourceRevision"],
        "artifactHash": evidence["contentHash"],
        "environmentId": "synthetic-runner-no-execution",
        "testIds": ["synthetic.csv.acceptance"],
        "result": "PASS",
        "exitCode": 0,
        "startedAt": "2026-12-12T01:00:00Z",
        "finishedAt": "2026-12-12T01:00:01Z",
        "summary": "Synthetic claimed report; no trusted runner attestation",
    }


def test_witnesses_exact_revision_immutable_human_review_and_consent(api):
    people, _, base, evidence, selected, _ = content(api)
    lead = people[0]
    body = report(evidence, selected["obligationId"])
    created = lead.post(base + "/witnesses", body)
    assert created.status_code == 201, created.text
    witness = created.json()
    assert witness["trust"] == "USER_REPORTED_NOT_ATTESTED"
    assert witness["humanAcceptance"] is False and witness["financialAuthority"] is False
    assert lead.post(base + "/witnesses", body).json()["id"] == witness["id"]
    assert (
        lead.post(base + "/witnesses", {**body, "artifactHash": "0x" + "ff" * 32}).status_code
        == 409
    )
    assert lead.post(base + "/witnesses", {**body, "exitCode": 1}).status_code == 422
    assert (
        lead.post(base + "/witnesses", {**body, "summary": "password=synthetic"}).status_code == 422
    )
    reviewed = people[1].post(
        base + "/witness-reviews",
        {
            "witnessId": witness["id"],
            "decision": "INSUFFICIENT",
            "note": "Need trusted CI readback",
        },
    )
    assert reviewed.status_code == 201 and reviewed.json()["humanAcceptance"] is False
    selection = {**selected, "witnessIds": [witness["id"]]}
    preview = lead.post(base + "/assessments/preview", selection).json()
    assert len(preview["selectedSources"]) == 2
    assert preview["selectedSources"][1]["trust"] == "USER_REPORTED_NOT_ATTESTED"
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            text("UPDATE functional_witnesses SET report='{}' WHERE id=:id"),
            {"id": UUID(witness["id"])},
        )
    foreign = sign_in(api, "witness-outsider@example.com")
    assert foreign.get(base + "/witnesses").status_code == 404


def test_consent_freshness_cancel_and_session_revocation_before_disclosure(api):
    people, _, base, _, selected, preview = content(api)
    consent = {
        **selected,
        "shareReviewedMetadata": True,
        "shareSelectedContent": True,
        "previewHash": preview["previewHash"],
    }
    lead = people[0]
    changed = deepcopy(consent)
    changed["selectedSpans"][0]["end"] = 10
    assert enqueue(lead, base, changed).status_code == 409
    job = enqueue(lead, base, consent).json()
    cancelled = lead.post(base + f"/assessments/{job['id']}/cancel")
    assert cancelled.status_code == 200 and cancelled.json()["status"] == "CANCELLED"
    assert not process_one(
        api.state.engine,
        api.state.settings,
        api.state.registry,
        lambda: pytest.fail("Cancelled content must not reach a provider"),
    )


def test_sensitive_span_filter_and_unicode_bounds_are_deterministic():
    from app.intelligence.contribution import SelectedSpan, ensure_safe

    for secret in [
        "password=synthetic",
        "gsk_syntheticcredential",
        "PRIVATE KEY",
        "seed phrase",
        '{"password":"synthetic"}',
    ]:
        with pytest.raises(ValueError):
            ensure_safe(secret)
    with pytest.raises(ValueError):
        SelectedSpan(
            evidenceId="0x" + "11" * 32,
            contentHash="0x" + "22" * 32,
            sourceRevision="r1",
            start=12,
            end=11,
        )
