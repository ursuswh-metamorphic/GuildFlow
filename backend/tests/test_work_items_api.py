import copy
from uuid import UUID

import pytest
from conftest import ORIGIN, manifest_for, setup_team, sign_in
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from test_agreement_api import fake_activation, freeze, typed_signature


def draft(lead, project, manifest, expected=0):
    return lead.post(
        f"/projects/{project['id']}/milestones",
        {"expectedRevision": expected, "milestone": manifest["milestones"][0]},
    )


def test_milestone_revisions_task_roles_and_self_reported_status(api):
    people, _, project = setup_team(api)
    lead, second = people[:2]
    manifest = manifest_for(project, people)
    assert draft(second, project, manifest).status_code == 403
    one = draft(lead, project, manifest)
    assert one.status_code == 201, one.text
    assert draft(lead, project, manifest).status_code == 409
    changed = copy.deepcopy(manifest)
    changed["milestones"][0]["scope"] = "Prospective changed scope"
    two = draft(lead, project, changed, 1)
    assert two.status_code == 201
    body = {
        "milestoneId": manifest["milestones"][0]["milestoneId"],
        "assigneeId": second.user["id"],
        "title": "Synthetic task",
        "acceptanceCriteria": "Coordination only",
    }
    assert second.post(f"/projects/{project['id']}/tasks", body).status_code == 403
    created = lead.post(f"/projects/{project['id']}/tasks", body)
    assert created.status_code == 201, created.text
    task = created.json()
    headers = {"Origin": ORIGIN, "X-CSRF-Token": second.csrf}
    status = second.client.patch(
        f"/api/v1/tasks/{task['id']}",
        json={"expectedRevision": 1, "status": "ACCEPTED"},
        headers=headers,
    )
    assert status.status_code == 200 and status.json()["financialAcceptance"] is False
    assert (
        second.client.patch(
            f"/api/v1/tasks/{task['id']}",
            json={"expectedRevision": 1, "status": "TODO"},
            headers=headers,
        ).status_code
        == 409
    )
    assert lead.get(f"/projects/{project['id']}").json()["activeVersion"] == "0"
    outsider = sign_in(api, "work-outsider@example.com")
    assert outsider.get(f"/projects/{project['id']}/tasks").status_code == 404
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            text("UPDATE milestone_drafts SET payload='{}' WHERE id=:id"),
            {"id": UUID(one.json()["id"])},
        )


def test_signed_criteria_cannot_be_edited_but_status_is_nonfinancial(api):
    people, _, project = setup_team(api)
    lead = people[0]
    manifest = manifest_for(project, people)
    assert draft(lead, project, manifest).status_code == 201
    task = lead.post(
        f"/projects/{project['id']}/tasks",
        {
            "milestoneId": manifest["milestones"][0]["milestoneId"],
            "assigneeId": lead.user["id"],
            "title": "Original",
            "acceptanceCriteria": "Original criteria",
        },
    ).json()
    assert freeze(lead, project, manifest).status_code == 201
    headers = {"Origin": ORIGIN, "X-CSRF-Token": lead.csrf}
    changed = lead.client.patch(
        f"/api/v1/tasks/{task['id']}",
        json={"expectedRevision": 1, "acceptanceCriteria": "Hidden rewrite"},
        headers=headers,
    )
    assert changed.status_code == 409
    assert (
        lead.client.patch(
            f"/api/v1/tasks/{task['id']}",
            json={"expectedRevision": 1, "status": "SUBMITTED"},
            headers=headers,
        ).status_code
        == 200
    )


def test_advisory_majority_revotes_and_unanimous_activation_link(api):
    people, _, project = setup_team(api)
    lead, second, third, client, resolver = people
    manifest = manifest_for(project, people)
    body = {
        "type": "AMENDMENT",
        "baseVersion": "0",
        "changes": {"milestones": manifest["milestones"]},
        "rationale": "Reviewed proposal",
    }
    assert resolver.post(f"/projects/{project['id']}/proposals", body).status_code == 403
    created = client.post(f"/projects/{project['id']}/proposals", body)
    assert created.status_code == 201, created.text
    proposal = created.json()
    path = f"/proposals/{proposal['id']}/votes"
    assert lead.post(path, {"vote": "YES"}).json()["status"] == "OPEN"
    majority = second.post(path, {"vote": "YES"}).json()
    assert majority["status"] == "APPROVED" and majority["advisoryOnly"] is True
    assert lead.get(f"/projects/{project['id']}").json()["activeVersion"] == "0"
    assert client.post(path, {"vote": "YES"}).status_code in {403, 422}
    assert second.post(path, {"vote": "NO"}).json()["status"] == "OPEN"
    assert third.post(path, {"vote": "NO"}).json()["status"] == "REJECTED"
    candidate = lead.post(
        f"/projects/{project['id']}/agreements/freeze",
        {"baseVersion": "0", "manifest": manifest, "proposalId": proposal["id"]},
    )
    assert candidate.status_code == 201, candidate.text
    candidate = candidate.json()
    assert lead.get(f"/agreements/{candidate['id']}/activation").status_code == 409
    # Unit receipt double only. Real unanimous signatures and chain flow are separate E2E.
    fake_activation(api, candidate, manifest)
    assert (
        lead.post(
            f"/agreements/{candidate['id']}/confirm", {"txHash": "0x" + "ac" * 32}
        ).status_code
        == 200
    )
    current = lead.get(f"/projects/{project['id']}/proposals").json()["items"][0]
    assert current["status"] == "APPLIED"
    assert lead.post(path, {"vote": "YES"}).status_code == 409
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            text("UPDATE proposals SET rationale='rewritten' WHERE id=:id"),
            {"id": UUID(proposal["id"])},
        )


def activated(api, two=False):
    people, _, project = setup_team(api)
    lead = people[0]
    manifest = manifest_for(project, people)
    if two:
        m = copy.deepcopy(manifest["milestones"][0])
        m["milestoneId"] = "0x" + "02" * 32
        manifest["milestones"].append(m)
    one = freeze(lead, project, manifest).json()
    fake_activation(api, one, manifest)
    assert (
        lead.post(f"/agreements/{one['id']}/confirm", {"txHash": "0x" + "ab" * 32}).status_code
        == 200
    )
    return people, project, manifest, one


def pin(api, manifest, candidate):
    mid = manifest["milestones"][0]["milestoneId"]
    api.state.registry.funded[mid] = {"version": "1", "termsHash": candidate["terms"][0]["leaf"]}


def amendment(manifest, one):
    changed = copy.deepcopy(manifest)
    changed["version"] = "2"
    changed["prevHash"] = one["manifestHash"]
    return changed


def test_unfunded_amendment_allowed_funded_scope_and_terms_pinned(api):
    people, project, manifest, one = activated(api, True)
    lead = people[0]
    pin(api, manifest, one)
    for attack in ["amount", "scope", "remove"]:
        changed = amendment(manifest, one)
        if attack == "amount":
            allocations = changed["milestones"][0]["allocations"]
            allocations[0]["amount"] = "71000000"
            allocations[1]["amount"] = "64000000"
        elif attack == "scope":
            changed["scope"] = "Hidden funded scope rewrite"
        else:
            changed["milestones"].pop(0)
        response = freeze(lead, project, changed, "1")
        assert response.status_code == 409, response.text
    changed = amendment(manifest, one)
    changed["milestones"][1]["scope"] = "Unfunded prospective scope"
    assert freeze(lead, project, changed, "1").status_code == 201
    assert draft(lead, project, manifest).status_code == 409


def test_funding_after_freeze_blocks_new_signatures_and_activation(api):
    people, project, manifest, one = activated(api)
    lead = people[0]
    changed = amendment(manifest, one)
    changed["scope"] = "Allowed while all work is unfunded"
    candidate = freeze(lead, project, changed, "1")
    assert candidate.status_code == 201, candidate.text
    candidate = candidate.json()
    pin(api, manifest, one)
    response = lead.post(
        f"/agreements/{candidate['id']}/signatures",
        {"signer": lead.wallet, "signature": typed_signature(lead, candidate["typedData"])},
    )
    assert response.status_code == 409
    assert lead.get(f"/agreements/{candidate['id']}/activation").status_code == 409


def test_unfunded_scope_revisions_and_stale_proposals(api):
    people, project, manifest, one = activated(api)
    lead = people[0]
    body = {
        "type": "SCOPE",
        "baseVersion": "0",
        "changes": {"scope": "Stale"},
        "rationale": "Stale proposal",
    }
    assert lead.post(f"/projects/{project['id']}/proposals", body).status_code == 409
    changed = amendment(manifest, one)
    changed["scope"] = "Safe entirely unfunded revision"
    assert freeze(lead, project, changed, "1").status_code == 201
