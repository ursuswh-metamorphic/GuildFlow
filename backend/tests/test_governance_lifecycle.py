"""Entire synthetic API governance journey; explicit registry/model doubles, real signatures."""

from copy import deepcopy
from uuid import UUID

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from test_agreement_api import fake_activation, typed_signature
from test_intelligence import successful
from test_work_items_api import pin


def test_synthetic_preferences_rejection_revision_signatures_activation_and_funded_preservation(
    api,
):
    people, project, manifest, original, base, _, _, job = successful(api)
    lead, second, third = people[:3]
    project_path = f"/projects/{project['id']}"
    preference = f"/intelligence/analyses/{job['id']}/preferences"
    for decision in ["PREFER", "WITHDRAW", "APPROVE"]:
        response = lead.post(
            preference,
            {
                "analysisId": job["id"],
                "optionId": "O1",
                "decision": decision,
                "note": "Synthetic fixture decision",
            },
        )
        assert response.status_code == 200 and response.json()["financialAuthorization"] is False
    history = lead.get(f"/intelligence/analyses/{job['id']}/preference-history").json()
    assert [row["decision"] for row in history] == ["PREFER", "WITHDRAW", "APPROVE"]
    assert all(row["historicalBackfill"] is False for row in history)
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            text("UPDATE ai_preference_observations SET decision='APPROVE' WHERE id=:id"),
            {"id": UUID(history[0]["id"])},
        )
    pin(api, manifest, original)
    funded_before = deepcopy(api.state.registry.funded)
    prospective = deepcopy(manifest["milestones"][0])
    prospective["milestoneId"] = "0x" + "02" * 32
    prospective["scope"] = "Synthetic prospective CSV export; no funded work changed"
    terms = {
        "type": "SCOPE",
        "baseVersion": "1",
        "changes": {"milestones": [prospective]},
        "rationale": "Synthetic proposal, not an actual participant decision",
    }
    rejected = lead.post(project_path + "/proposals", terms)
    assert rejected.status_code == 201, rejected.text
    rejected_id = rejected.json()["id"]
    for person in [second, third]:
        vote = person.post(f"/proposals/{rejected_id}/votes", {"vote": "NO"})
    assert vote.json()["status"] == "REJECTED"
    prospective["acceptanceCriteria"] = "Export CSV with header and deterministic column ordering"
    draft = lead.post(
        project_path + "/milestones", {"expectedRevision": 0, "milestone": prospective}
    )
    assert draft.status_code == 201, draft.text
    revised = lead.post(
        project_path + "/proposals",
        {
            **terms,
            "changes": {"milestones": [prospective]},
            "rationale": "Explicit synthetic revision",
        },
    )
    assert revised.status_code == 201, revised.text
    revised_id = revised.json()["id"]
    for person in [lead, second]:
        vote = person.post(f"/proposals/{revised_id}/votes", {"vote": "YES"})
    assert vote.json()["status"] == "APPROVED" and vote.json()["advisoryOnly"] is True
    changed = deepcopy(manifest)
    changed["version"], changed["prevHash"] = "2", original["manifestHash"]
    changed["milestones"].append(prospective)
    frozen = lead.post(
        project_path + "/agreements/freeze",
        {"baseVersion": "1", "manifest": changed, "proposalId": revised_id},
    )
    assert frozen.status_code == 201, frozen.text
    candidate = frozen.json()
    assert candidate["manifest"]["milestones"][0] == manifest["milestones"][0]
    assert lead.get(f"/agreements/{candidate['id']}/activation").status_code == 409
    for person in people:
        response = person.post(
            f"/agreements/{candidate['id']}/signatures",
            {"signer": person.wallet, "signature": typed_signature(person, candidate["typedData"])},
        )
        assert response.status_code == 200, response.text
    assert lead.get(f"/agreements/{candidate['id']}/activation").status_code == 200
    fake_activation(api, candidate, changed)  # Explicit fixture, not a public/local receipt claim.
    confirmed = lead.post(f"/agreements/{candidate['id']}/confirm", {"txHash": "0x" + "bc" * 32})
    assert confirmed.status_code == 200, confirmed.text
    assert lead.get(project_path).json()["activeVersion"] == "2"
    assert api.state.registry.funded == funded_before
    proposals = lead.get(project_path + "/proposals").json()["items"]
    assert next(p for p in proposals if p["id"] == revised_id)["status"] == "APPLIED"
    assert lead.post(f"/proposals/{rejected_id}/votes", {"vote": "YES"}).status_code == 409
    stale = lead.get(f"/intelligence/analyses/{job['id']}/freshness").json()
    assert stale["state"] == "STALE" and stale["actionable"] is False
