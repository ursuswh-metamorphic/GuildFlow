"""Real PostgreSQL/API workflow; explicitly injected model and registry doubles."""

import json
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import httpx
import pytest
from conftest import ORIGIN, sign_in
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from test_work_items_api import activated

from app.auth.models import LoginSession
from app.intelligence.assessment import process_one
from app.intelligence.models import AlignmentJob
from app.intelligence.provider import StructuredProvider


def prepare(api):
    people, project, manifest, _ = activated(api)
    lead = people[0]
    task = lead.post(
        f"/projects/{project['id']}/tasks",
        {
            "milestoneId": manifest["milestones"][0]["milestoneId"],
            "assigneeId": lead.user["id"],
            "title": "Synthetic CSV metadata",
            "acceptanceCriteria": "Check actual implementation separately",
        },
    ).json()
    uploaded = lead.client.post(
        f"/api/v1/projects/{project['id']}/evidence/upload",
        data={"taskId": task["id"]},
        files={"file": ("csv-note.txt", b"PRIVATE RAW NEVER SHARED", "text/plain")},
        headers={"Origin": ORIGIN, "X-CSRF-Token": lead.csrf, "Idempotency-Key": uuid4().hex},
    )
    assert uploaded.status_code == 201, uploaded.text
    api.state.settings.ai_enabled = True
    api.state.settings.ai_endpoint = "https://model.invalid/v1"
    api.state.settings.ai_model = "test-only"
    base = f"/projects/{project['id']}/intelligence"
    matrix = lead.get(base + "/evidence-matrix").json()
    selection = {
        "obligationId": matrix["rows"][0]["obligationId"],
        "evidenceIds": [matrix["rows"][0]["evidence"][0]["id"]],
    }
    response = lead.post(base + "/assessments/preview", selection)
    assert response.status_code == 200, response.text
    assert "PRIVATE RAW NEVER SHARED" not in response.text
    preview = response.json()
    consent = {**selection, "previewHash": preview["previewHash"], "shareReviewedMetadata": True}
    return people, project, base, selection, preview, consent


def enqueue(person, base, consent, key=None):
    return person.client.post(
        "/api/v1" + base + "/assessments",
        json=consent,
        headers={
            "Origin": ORIGIN,
            "X-CSRF-Token": person.csrf,
            "Idempotency-Key": str(key or uuid4()),
        },
    )


def model(api, preview, calls, on_send=None, malformed=False):
    obligation = preview["payload"]["obligations"][0]

    def respond(request):
        calls.append(json.loads(request.content))
        assert b"PRIVATE RAW NEVER SHARED" not in request.content
        if on_send:
            on_send()
        finding = {
            "obligationId": obligation["obligationId"],
            "agreementVersion": "1",
            "acceptanceCriterion": obligation["acceptanceCriterion"],
            "judgement": "INSUFFICIENT_EVIDENCE",
            "evidenceReferences": [],
            "citations": [],
            "contradictoryEvidence": [],
            "missingEvidence": ["Private source/tests not shared"],
            "uncertainty": ["Metadata alone does not prove functionality"],
            "recommendedHumanReview": "Review actual implementation and tests separately",
        }
        if malformed:
            finding["agreementVersion"] = "2"
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": json.dumps({"findings": [finding]})},
                    }
                ]
            },
        )

    return lambda: StructuredProvider(
        api.state.settings, httpx.MockTransport(respond), max_requests=1
    )


def test_review_consent_once_only_result_history_and_five_states(api):
    people, project, base, selection, preview, consent = prepare(api)
    lead = people[0]
    key = uuid4()
    denied = enqueue(lead, base, {**consent, "shareReviewedMetadata": False}, key)
    assert denied.status_code == 422
    accepted = enqueue(lead, base, consent, key)
    assert accepted.status_code == 202, accepted.text
    job_id = accepted.json()["id"]
    assert enqueue(lead, base, consent, key).json()["id"] == job_id
    assert enqueue(lead, base, {**consent, "previewHash": "0" * 64}, key).status_code == 409
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            text("UPDATE ai_alignment_jobs SET selection='{}' WHERE id=:id"), {"id": UUID(job_id)}
        )
    calls = []
    assert process_one(
        api.state.engine, api.state.settings, api.state.registry, model(api, preview, calls)
    )
    assert not process_one(
        api.state.engine, api.state.settings, api.state.registry, model(api, preview, calls)
    )
    assert len(calls) == 1
    result = lead.get(base + "/assessments").json()[0]
    assert result["status"] == "SUCCEEDED" and result["freshness"] == "CURRENT"
    assert result["functionalVerification"] == "NOT_ASSESSED"
    assert result["humanAcceptance"] == "CHECK_SEPARATE_SETTLEMENT"
    assert result["financialAuthority"] is False
    assert lead.get(f"/projects/{project['id']}").json()["activeVersion"] == "1"
    for sql in [
        "UPDATE ai_alignment_jobs SET result='{}' WHERE id=:id",
        "DELETE FROM ai_alignment_jobs WHERE id=:id",
    ]:
        with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
            db.execute(text(sql), {"id": UUID(job_id)})
    api.state.settings.ai_model = "different-model"
    assert lead.get(base + "/assessments").json()[0]["freshness"] == "STALE"


def test_cancel_queued_disclosure_and_shared_budget_not_a_new_quota(api):
    people, _, base, _, preview, consent = prepare(api)
    lead, other = people[:2]
    api.state.settings.ai_daily_jobs_per_user = 1
    accepted = enqueue(lead, base, consent)
    assert accepted.status_code == 202
    job_id = accepted.json()["id"]
    path = base + f"/assessments/{job_id}/cancel"
    assert other.post(path).status_code == 403
    assert lead.post(path).json()["status"] == "CANCELLED"
    assert lead.post(path).json()["status"] == "CANCELLED"
    calls = []
    assert not process_one(
        api.state.engine, api.state.settings, api.state.registry, model(api, preview, calls)
    )
    assert calls == []
    assert enqueue(lead, base, consent).status_code == 429
    issue = lead.post(base + "/issues", {"title": "Budget boundary"}).json()
    response = lead.client.post(
        "/api/v1" + base + "/analyses",
        json={
            "issueId": issue["id"],
            "expectedSequence": 1,
            "baseVersion": "1",
            "shareAuthorizedText": True,
            "maxProviderRequests": 4,
        },
        headers={"Origin": ORIGIN, "X-CSRF-Token": lead.csrf, "Idempotency-Key": str(uuid4())},
    )
    assert response.status_code == 429, response.text


@pytest.mark.parametrize(
    "change", ["model", "version", "session", "disabled", "expired", "invalid-output"]
)
def test_revocation_staleness_failures_and_crash_do_not_retry_or_disclose(api, change):
    people, _, base, _, preview, consent = prepare(api)
    lead = people[0]
    accepted = enqueue(lead, base, consent)
    assert accepted.status_code == 202
    if change == "model":
        api.state.settings.ai_model = "changed"
    elif change == "version":
        api.state.registry.version = 2
    elif change == "disabled":
        api.state.settings.ai_enabled = False
    elif change == "session":
        with Session(api.state.engine) as db, db.begin():
            row = db.scalar(
                select(AlignmentJob).where(AlignmentJob.id == UUID(accepted.json()["id"]))
            )
            db.get(LoginSession, row.session_id).revoked_at = datetime.now(UTC)
    elif change == "expired":
        with Session(api.state.engine) as db, db.begin():
            row = db.get(AlignmentJob, UUID(accepted.json()["id"]))
            row.status, row.lease_until = "RUNNING", datetime.now(UTC) - timedelta(seconds=1)
    calls = []
    provider = model(api, preview, calls, malformed=change == "invalid-output")
    assert process_one(api.state.engine, api.state.settings, api.state.registry, provider)
    assert len(calls) == (1 if change == "invalid-output" else 0)
    assert not process_one(api.state.engine, api.state.settings, api.state.registry, provider)
    with Session(api.state.engine) as db:
        row = db.get(AlignmentJob, UUID(accepted.json()["id"]))
        assert row.status in {"FAILED", "STALE"} and row.result is None


def test_metadata_preview_acl_foreign_evidence_configuration_and_mid_call_change(api):
    people, _, base, selection, preview, consent = prepare(api)
    lead = people[0]
    outsider = sign_in(api, "assessment-outsider@example.com")
    assert outsider.post(base + "/assessments/preview", selection).status_code == 404
    assert outsider.get(base + "/assessments").status_code == 404
    assert (
        lead.post(
            base + "/assessments/preview", {**selection, "evidenceIds": ["0x" + "99" * 32]}
        ).status_code
        == 409
    )
    assert enqueue(lead, base, {**consent, "previewHash": "0" * 64}).status_code == 409
    assert enqueue(lead, base, consent).status_code == 202
    calls = []

    def change():
        api.state.registry.version = 2

    assert process_one(
        api.state.engine,
        api.state.settings,
        api.state.registry,
        model(api, preview, calls, on_send=change),
    )
    assert len(calls) == 1
    result = lead.get(base + "/assessments").json()[0]
    assert result["status"] == "STALE" and result["result"] is None


def test_concurrent_worker_claims_have_one_disclosure_and_running_cannot_be_recalled(api):
    people, _, base, _, preview, consent = prepare(api)
    lead = people[0]
    accepted = enqueue(lead, base, consent)
    assert accepted.status_code == 202
    calls = []

    def on_send():
        response = lead.post(base + f"/assessments/{accepted.json()['id']}/cancel")
        assert response.status_code == 409

    factory = model(api, preview, calls, on_send=on_send)

    def run(_):
        return process_one(api.state.engine, api.state.settings, api.state.registry, factory)

    with ThreadPoolExecutor(max_workers=4) as pool:
        observed = list(pool.map(run, range(4)))
    assert sum(observed) == 1 and len(calls) == 1
    assert lead.get(base + "/assessments").json()[0]["status"] == "SUCCEEDED"
