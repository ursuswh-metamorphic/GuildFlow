from uuid import UUID, uuid4

import pytest
from conftest import ORIGIN, manifest_for, setup_team, sign_in
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from test_work_items_api import draft


def test_revisions_inbox_and_acl(api):
    people, _, project = setup_team(api)
    lead, second, third = people[:3]
    base = "/projects/" + project["id"]
    manifest = manifest_for(project, people)
    assert draft(lead, project, manifest).status_code == 201
    body = {
        "title": "First item",
        "description": "Private sample",
        "dueDate": "2027-01-02",
        "assigneeId": second.user["id"],
        "milestoneId": manifest["milestones"][0]["milestoneId"],
        "acceptanceCriteria": "Criteria",
    }
    created = lead.post(base + "/tasks", body)
    assert created.status_code == 201, created.text
    task = created.json()["id"]

    def edit(person, revision):
        return person.client.patch(
            "/api/v1/tasks/" + task,
            json={"expectedRevision": revision, "title": "Changed", "dueDate": None},
            headers={"Origin": ORIGIN, "X-CSRF-Token": person.csrf},
        )

    assert edit(second, 1).status_code == 403
    assert edit(lead, 1).status_code == 200
    assert edit(lead, 1).status_code == 409
    path = base + "/tasks/" + task + "/revisions"
    rows = second.get(path).json()
    assert [r["revision"] for r in rows] == [2, 1]
    assert rows[0]["snapshot"]["due_date"] is None
    assert rows[1]["snapshot"]["title"] == "First item"
    assert rows[0]["actor_id"] == lead.user["id"]
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(text("DELETE FROM task_revisions WHERE task_id=:id"), {"id": UUID(task)})
    event = second.get(base + "/activity?kind=TASK&q=first").json()["items"][0]
    key = event["event_key"]
    assert second.get(base + "/activity?entity=" + task).json()["items"][0]["detail"] == "Changed"
    assert second.get("/inbox").json()["items"][0]["event_key"] == key
    assert third.get("/inbox").json()["items"] == []
    read = {"keys": [key, key]}
    assert third.post("/inbox/read", read).status_code == 404
    assert second.client.post("/api/v1/inbox/read", json=read).status_code == 403
    for _ in range(2):
        assert second.post("/inbox/read", read).json() == [key]
    assert second.get("/inbox").json()["items"][0]["seen"]
    assert (
        second.client.patch(
            "/api/v1/tasks/" + task,
            json={"expectedRevision": 2, "description": "unauthorized", "status": "SUBMITTED"},
            headers={"Origin": ORIGIN, "X-CSRF-Token": second.csrf},
        ).status_code
        == 403
    )
    assert lead.get(path).json() == rows
    outsider = sign_in(api, "private-outsider@example.com")
    for url in (path, base + "/activity?q=first", base + "/activity?event=" + key):
        assert outsider.get(url).status_code == 404


def test_history_after_old_limits_and_cursor_scope(api):
    people, _, project = setup_team(api)
    lead = people[0]
    base = "/projects/" + project["id"]
    service = base + "/intelligence"
    with Session(api.state.engine) as db, db.begin():
        values = {"project": UUID(project["id"]), "actor": UUID(lead.user["id"]), "issue": uuid4()}
        db.execute(
            text("""INSERT INTO ai_issues(id,project_id,title,created_by)
          SELECT gen_random_uuid(),:project,'Other '||i,:actor FROM generate_series(1,31) i"""),
            values,
        )
        db.execute(
            text("""INSERT INTO ai_issues(id,project_id,title,created_by)
          VALUES(:issue,:project,'Find older thread',:actor)"""),
            values,
        )
        db.execute(
            text("""INSERT INTO ai_discussion_events
          (id,project_id,sequence,issue_id,participant_id,base_version,message)
          SELECT gen_random_uuid(),:project,i,:issue,:actor,'0','Post '||i
          FROM generate_series(1,105) i"""),
            values,
        )
    issue = str(values["issue"])
    assert lead.post(service + "/issues", {"title": "Still open"}).status_code == 201
    assert (
        lead.post(
            service + "/discussion",
            {"expectedSequence": 105, "message": "Last", "baseVersion": "0", "issueId": issue},
        ).status_code
        == 201
    )
    first = lead.get(service + "?issueId=" + issue).json()
    assert len(first["events"]) == 100 and first["events"][0]["sequence"] == 7
    older = lead.get(service + "?issueId=" + issue + "&before=7").json()
    assert len(older["events"]) == 6 and older["nextSequence"] == 106
    assert lead.get(base + "/activity?kind=ISSUE&q=older").json()["items"][0]["entity"] == issue
    path = base + "/activity?kind=DISCUSSION&limit=20"
    cursor = ""
    keys = []
    while True:
        page = lead.get(path + cursor).json()
        keys.extend(r["event_key"] for r in page["items"])
        if not page["nextCursor"]:
            break
        cursor = "&cursor=" + page["nextCursor"]
    assert len(set(keys)) == len(keys) == 106
    assert lead.get(base + "/activity?kind=ISSUE" + cursor).json()["items"] == []
    assert lead.get(base + "/activity?limit=101").status_code == 422


def test_project_source_is_pinned_and_updates_are_serialized(api):
    from concurrent.futures import ThreadPoolExecutor

    from test_alignment_workflow import prepare

    people, project, _, selection, _, _ = prepare(api)
    lead = people[0]
    base = f"/projects/{project['id']}"
    task = lead.get(base + "/tasks").json()["items"][0]
    event = "evidence/" + selection["evidenceIds"][0]
    api.state.settings.ai_enabled = False

    def update():
        return lead.client.patch(
            "/api/v1/tasks/" + task["id"],
            json={"expectedRevision": 1, "status": "SUBMITTED"},
            headers={"Origin": ORIGIN, "X-CSRF-Token": lead.csrf},
        ).status_code

    with ThreadPoolExecutor(2) as pool:
        futures = [pool.submit(update) for _ in range(2)]
        assert sorted(f.result() for f in futures) == [200, 409]
    source = lead.get(base + "/source?event=" + event)
    assert source.status_code == 200, source.text
    assert source.json()["taskKey"] == "task/" + task["id"] + "/1"
    original = lead.get(base + "/source?event=" + source.json()["taskKey"]).json()
    assert "TODO" in original["body"] and "SUBMITTED" not in original["body"]
    assert "PRIVATE RAW" not in lead.get(base + "/activity?q=PRIVATE").text
    assert lead.get(base + "/source?event=task/" + str(uuid4()) + "/1").status_code == 404


def test_advisory_notifications_follow_authorized_actions(api):
    people, _, project = setup_team(api)
    lead, second, _, client, resolver = people
    base = f"/projects/{project['id']}"
    manifest = manifest_for(project, people)
    proposal = client.post(
        base + "/proposals",
        {
            "type": "AMENDMENT",
            "baseVersion": "0",
            "changes": {"milestones": manifest["milestones"]},
            "rationale": "Review this milestone",
        },
    ).json()
    key = "proposal/" + proposal["id"]

    def keys(person):
        return {r["event_key"] for r in person.get("/inbox").json()["items"]}

    assert key in keys(lead) and key not in keys(resolver)
    for vote in ["YES", "YES", "NO", "NO"]:
        assert (
            lead.post("/proposals/" + proposal["id"] + "/votes", {"vote": vote}).status_code == 200
        )
    assert key not in keys(lead) and key in keys(second)
    votes = lead.get(base + "/activity?kind=VOTE").json()["items"]
    assert [v["headline"] for v in votes] == ["Advisory vote · NO", "Advisory vote · YES"]
    first = second.get("/inbox?limit=1").json()
    assert first["items"][0]["event_key"] == votes[0]["event_key"]
    older = second.get("/inbox?limit=1&cursor=" + first["nextCursor"]).json()
    assert older["items"][0]["event_key"] == votes[1]["event_key"]
    assert lead.get("/inbox?cursor=" + first["nextCursor"]).json()["items"] == []
    assert second.post("/inbox/read", {"keys": [key, "issue/" + str(uuid4())]}).status_code == 404
    assert all(not item["seen"] for item in second.get("/inbox").json()["items"])
    assert lead.get(base).json()["activeVersion"] == "0"
