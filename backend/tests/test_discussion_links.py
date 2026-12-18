"""Discussion pointers are scoped annotations, never governance or model commands."""

from uuid import uuid4

import pytest
from conftest import setup_team, sign_in
from pydantic import ValidationError
from test_alignment_workflow import prepare
from test_intelligence import issue_and_event, successful

from app.intelligence.schemas import DiscussionCreate


@pytest.mark.parametrize(
    "patch",
    [
        {"message": "   "},
        {"message": "a\x00b"},
        {"link": {"kind": "TASK", "targetId": str(uuid4())}, "issueId": None},
        {"link": {"kind": "REQUEST_COMPLETION", "decision": "EXECUTE"}},
        {"link": {"kind": "REQUIREMENT", "targetId": str(uuid4()), "requirementId": "R1"}},
        {"link": {"kind": "EVIDENCE", "targetId": str(uuid4())}},
    ],
)
def test_invalid_discussion(patch):
    with pytest.raises(ValidationError):
        DiscussionCreate.model_validate(
            {
                "message": "Review",
                "issueId": str(uuid4()),
                "expectedSequence": 1,
                "baseVersion": "1",
                **patch,
            }
        )


def test_manual_links_without_provider_and_foreign_project_isolation(api):
    others, _, foreign = setup_team(api)
    people, project, base, selection, _, _ = prepare(api)
    api.state.settings.ai_enabled = False
    lead = people[0]
    project_path = f"/projects/{project['id']}"
    current = lead.get(project_path).json()
    _, issue, _ = issue_and_event(lead, current)
    other, other_issue, _ = issue_and_event(others[0], foreign)
    task = lead.get(project_path + "/tasks").json()["items"][0]
    for seq, link in enumerate(
        [
            {"kind": "EVIDENCE", "targetId": selection["evidenceIds"][0]},
            {"kind": "TASK", "targetId": task["id"]},
            {"kind": "REQUEST_COMPLETION"},
            {"kind": "REQUEST_CANCELLATION"},
        ],
        1,
    ):
        payload = {
            "baseVersion": current["activeVersion"],
            "expectedSequence": seq,
            "issueId": issue["id"],
            "link": link,
            "message": "Review manually",
        }
        if "targetId" in link:
            denied = others[0].post(
                other + "/discussion",
                {
                    **payload,
                    "issueId": other_issue["id"],
                    "baseVersion": "0",
                    "expectedSequence": 1,
                },
            )
            assert denied.status_code == 404
        response = lead.post(base + "/discussion", payload)
        assert response.status_code == 201, response.text
        assert response.json()["link"] == link
        assert lead.post(base + "/discussion", payload).status_code == 409
    overview = lead.get(base)
    assert "PRIVATE RAW" not in overview.text
    assert overview.json()["analyses"] == []
    assert len(overview.json()["events"]) == 5
    assert lead.get(project_path).json() == current


def test_review_tracks_exact_requirement_without_mutating_source_or_voting(api):
    people, project, _, _, base, issue, event, job = successful(api)
    lead = people[0]
    other = lead.post(base + "/issues", {"title": "Unrelated topic"}).json()
    link = {
        "kind": "REQUIREMENT",
        "targetId": job["id"],
        "requirementId": job["result"]["analysis"]["requirements"][0]["id"],
        "decision": "CORRECT",
    }
    payload = {
        "expectedSequence": 1,
        "baseVersion": project["activeVersion"],
        "issueId": issue["id"],
        "message": "Only export public fields.",
        "link": link,
    }
    for patch in [{"issueId": other["id"]}, {"link": {**link, "requirementId": "R999"}}]:
        assert lead.post(base + "/discussion", {**payload, **patch}).status_code == 404
    assert lead.post(base + "/discussion", {**payload, "baseVersion": "0"}).status_code == 409
    for seq, decision in enumerate(["CORRECT", "REJECT", "APPROVE"], 1):
        response = lead.post(
            base + "/discussion",
            {**payload, "expectedSequence": seq, "link": {**link, "decision": decision}},
        )
        assert response.status_code == 201, response.text
    history = lead.get(base).json()
    assert history["events"][0] == event
    original = base + "/discussion/" + history["events"][1]["id"] + "/original"
    assert lead.get(original).json() == job["result"]["analysis"]["requirements"][0]
    assert lead.get(base + "/discussion/" + event["id"] + "/original").status_code == 404
    outsider = sign_in(api, "discussion-outsider@example.com")
    assert outsider.get(original).status_code == 404
    snapshot = f"/projects/{project['id']}/citation?analysis={job['id']}&sourceId="
    assert lead.get(snapshot + "event:" + event["id"]).json()["body"] == event["message"]
    assert outsider.get(snapshot + "event:" + event["id"]).status_code == 404
    assert lead.get(snapshot + "party:" + lead.user["id"]).status_code == 404
    assert [row["link"]["decision"] for row in history["events"][1:]] == [
        "CORRECT",
        "REJECT",
        "APPROVE",
    ]
    assert history["analyses"][0]["result"] == job["result"]
    assert all(not row["preferences"] for row in history["issues"])
