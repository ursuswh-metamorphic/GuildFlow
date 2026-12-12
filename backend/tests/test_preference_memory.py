"""Authenticated fixture decisions, not real humans/model measurements."""

from uuid import UUID, uuid4

from sqlalchemy.orm import Session
from test_intelligence import FixtureProvider, enqueue, successful

from app.auth.dependencies import Actor
from app.auth.models import User
from app.intelligence.context import ProjectContextAssembler
from app.intelligence.models import AnalysisJob
from app.intelligence.service import assert_current, process_one, timing_input


def test_preferences_do_not_self_invalidate_but_invalidate_later_analysis(api):
    people, project, _, _, base, issue, _, job = successful(api)
    lead, second = people[:2]
    endpoint = f"/intelligence/analyses/{job['id']}/preferences"
    body = {"analysisId": job["id"], "optionId": "O1", "decision": "APPROVE", "note": "Demo"}
    assert lead.post(endpoint, body).status_code == 200
    body["decision"] = "DISAGREE"
    assert second.post(endpoint, body).status_code == 200
    # First response does not block a second response on the same analysis.
    context = lead.get(base + f"/context?issueId={issue['id']}").json()["context"]
    history = [s for s in context["sources"] if s["kind"] == "PREFERENCE"]
    assert len(history) == 2
    assert all(s["trust"] == "AUTHENTICATED_ADVISORY_PREFERENCE" for s in history)
    assert all(s["version"] == "1" and s["observed_at"] for s in history)
    assert all('"financialAuthorization": false' in s["text"] for s in history)
    assert [s for s in timing_input(context)["context"]["sources"] if s["kind"] == "PREFERENCE"]
    next_job = enqueue(api, lead, project, issue, key=str(uuid4())).json()
    assert next_job["id"] != job["id"]
    assert process_one(api.state.engine, api.state.settings, api.state.registry, FixtureProvider)
    assert lead.get(base).json()["analyses"][0]["status"] == "SUCCEEDED"
    # Updating a prior option is material to a newer analysis, and must stale it.
    body["decision"] = "DISAGREE"
    assert lead.post(endpoint, body).status_code == 200
    newer_endpoint = f"/intelligence/analyses/{next_job['id']}/preferences"
    body["analysisId"] = next_job["id"]
    assert lead.post(newer_endpoint, body).status_code == 409


def test_memory_excludes_other_issues_and_own_job_for_freshness(api):
    people, project, _, _, base, issue, _, job = successful(api)
    lead = people[0]
    assert (
        lead.post(
            f"/intelligence/analyses/{job['id']}/preferences",
            {
                "analysisId": job["id"],
                "optionId": "O1",
                "decision": "PREFER",
            },
        ).status_code
        == 200
    )
    other = lead.post(base + "/issues", {"title": "Separate issue"}).json()
    context = lead.get(base + f"/context?issueId={other['id']}").json()["context"]
    assert not any(s["kind"] == "PREFERENCE" for s in context["sources"])
    with Session(api.state.engine) as db:
        row = db.get(AnalysisJob, UUID(job["id"]))
        identity = Actor(db.get(User, UUID(lead.user["id"])), None, "test-only")
        current = assert_current(db, row, api.state.registry, identity)
        assert not any(s["kind"] == "PREFERENCE" for s in current["sources"])
        assembled, _ = ProjectContextAssembler().assemble(
            db,
            row.project_id,
            identity,
            api.state.registry,
            row.issue_id,
        )
        assert any(s["kind"] == "PREFERENCE" for s in assembled["sources"])
