"""Read-only current-state guidance; action routes still independently reauthorize."""

from conftest import sign_in
from test_intelligence import enqueue, issue_and_event, successful

from app.core.errors import APIError


def test_current_and_changed_proposal_context_readback(api):
    people, project, _, _, base, _, _, job = successful(api)
    lead = people[0]
    route = f"/intelligence/analyses/{job['id']}/freshness"
    assert lead.get(route).json() == {
        "analysisId": job["id"],
        "state": "CURRENT",
        "actionable": True,
    }
    # New coordination proposal, no version/discussion change: old UI missed this.
    response = lead.post(
        f"/projects/{project['id']}/proposals",
        {
            "type": "SCOPE",
            "baseVersion": "1",
            "changes": {"scope": "Proposed new scope"},
            "rationale": "Fixture only, no signatures or funding",
        },
    )
    assert response.status_code == 201, response.text
    assert lead.get(route).json()["state"] == "STALE"
    assert lead.get(base).json()["analyses"][0]["status"] == "SUCCEEDED"


def test_acl_before_rpc_and_unavailable_fails_closed(api):
    people, _, _, _, _, _, _, job = successful(api)
    route = f"/intelligence/analyses/{job['id']}/freshness"
    outsider = sign_in(api, "freshness-outsider@example.com")

    def unavailable(*_args, **_kwargs):
        raise APIError(503, "RPC_UNAVAILABLE", "No confirmed state")

    api.state.registry.snapshot = unavailable
    assert outsider.get(route).status_code == 404
    response = people[0].get(route)
    assert response.status_code == 200
    assert response.json()["state"] == "UNAVAILABLE" and response.json()["actionable"] is False


def test_queued_analysis_cannot_enable_actions(api):
    from conftest import setup_team

    people, _, project = setup_team(api)
    _, issue, _ = issue_and_event(people[0], project)
    job = enqueue(api, people[0], project, issue).json()
    assert people[0].get(f"/intelligence/analyses/{job['id']}/freshness").json() == {
        "analysisId": job["id"],
        "state": "INCOMPLETE",
        "actionable": False,
    }
