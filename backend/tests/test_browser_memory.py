"""Optional real Next UI to FastAPI TestClient bridge. No public API or owner session."""

import json
import os
import subprocess
from pathlib import Path

import pytest
from conftest import ORIGIN
from test_intelligence import successful


@pytest.mark.skipif(os.getenv("GF_BROWSER_MEMORY") != "1", reason="Needs built Next on 3197")
def test_human_review_in_browser(api):
    people, project, manifest, _, base, _, _, job = successful(api)
    task = people[0].post(
        f"/projects/{project['id']}/tasks",
        {
            "title": "Review access rules",
            "milestoneId": manifest["milestones"][0]["milestoneId"],
            "assigneeId": people[0].user["id"],
            "acceptanceCriteria": "Check export permissions",
        },
    )
    assert task.status_code == 201
    api.state.settings.ai_enabled = False
    issue = job["issueId"]
    assert (
        people[1]
        .post(
            base + "/discussion",
            {
                "issueId": issue,
                "expectedSequence": 1,
                "baseVersion": "1",
                "message": "Please check the access rules.",
            },
        )
        .status_code
        == 201
    )
    upload = f"/api/v1/projects/{project['id']}/evidence/upload"
    lead = people[0]
    root = Path(__file__).resolve().parents[2]
    with subprocess.Popen(
        ["node", "scripts/browser-memory.mjs"],
        cwd=os.getenv("GF_TEST_NODE_ROOT", root),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf8",
    ) as browser:
        try:
            for line in browser.stdout:
                req = json.loads(line)
                assert req["path"].startswith("/api/v1/")
                assert req["method"] == "GET" or (
                    req["method"] == "POST"
                    and req["path"]
                    in ("/api/v1" + base + "/discussion", "/api/v1/inbox/read", upload)
                )
                response = lead.client.request(
                    req["method"],
                    req["path"],
                    content=req["body"],
                    headers={
                        "Origin": ORIGIN,
                        "X-CSRF-Token": req["csrf"],
                        "Content-Type": req.get("contentType", "application/json"),
                        **({"Idempotency-Key": req["key"]} if req.get("key") else {}),
                    },
                )
                browser.stdin.write(
                    json.dumps({"status": response.status_code, "body": response.text}) + "\n"
                )
                browser.stdin.flush()
            assert browser.wait(timeout=15) == 0
        finally:
            if browser.poll() is None:
                browser.kill()
    history = lead.get(base).json()
    assert len(history["analyses"]) == 1
    assert history["analyses"][0]["result"] == job["result"]
    assert history["events"][-2]["link"]["decision"] == "CORRECT"
    assert history["events"][-1]["link"]["kind"] == "REQUEST_COMPLETION"
