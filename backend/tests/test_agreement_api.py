import copy
from concurrent.futures import ThreadPoolExecutor
from uuid import UUID, uuid4

import pytest
from conftest import ORIGIN, manifest_for, setup_team, sign_in
from eth_account.messages import encode_typed_data
from fastapi.testclient import TestClient
from sqlalchemy import select, text, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.agreements.models import AgreementCandidate, AgreementSignature, AgreementTerm
from app.auth.models import WalletLink


def freeze(lead, project, manifest, base="0"):
    return lead.post(
        f"/projects/{project['id']}/agreements/freeze", {"baseVersion": base, "manifest": manifest}
    )


def typed_signature(person, payload):
    return (
        "0x"
        + bytes(person.key.sign_message(encode_typed_data(full_message=payload)).signature).hex()
    )


def test_freeze_all_parties_sign_and_build_simulated_activation(api):
    people, _, project = setup_team(api)
    lead = people[0]
    manifest = manifest_for(project, people)
    frozen = freeze(lead, project, manifest)
    assert frozen.status_code == 201, frozen.text
    candidate = frozen.json()
    assert candidate["manifest"] == manifest
    assert candidate["manifestHash"] != "0x" + "00" * 32
    assert len(candidate["terms"]) == 1
    assert lead.get(f"/agreements/{candidate['id']}/activation").status_code == 409
    for person in people:
        payload = {
            "signer": person.wallet,
            "signature": typed_signature(person, candidate["typedData"]),
        }
        response = person.post(f"/agreements/{candidate['id']}/signatures", payload)
        assert response.status_code == 200, response.text
        assert person.post(f"/agreements/{candidate['id']}/signatures", payload).status_code == 200
    built = lead.get(f"/agreements/{candidate['id']}/activation")
    assert built.status_code == 200, built.text
    assert built.json()["to"] == project["registry"]
    assert built.json()["value"] == "0" and built.json()["gasEstimate"] == "300000"
    with Session(api.state.engine) as db:
        assert len(db.scalars(select(AgreementSignature)).all()) == 5
    unknown = lead.post(f"/agreements/{candidate['id']}/confirm", {"txHash": "0x" + "ab" * 32})
    assert unknown.status_code == 200 and unknown.json()["status"] == "pending"
    assert unknown.json()["agreement"]["status"] == "SIGNING"
    assert lead.get(f"/projects/{project['id']}").json()["activeVersion"] == "0"


def test_signer_acl_and_signature_domain_attacks(api):
    people, _, project = setup_team(api)
    lead, second = people[:2]
    candidate = freeze(lead, project, manifest_for(project, people)).json()
    body = {"signer": second.wallet, "signature": typed_signature(second, candidate["typedData"])}
    assert lead.post(f"/agreements/{candidate['id']}/signatures", body).status_code == 403
    for field, value in [("chainId", 1), ("verifyingContract", "0x" + "12" * 20)]:
        wrong = copy.deepcopy(candidate["typedData"])
        wrong["domain"][field] = value
        body = {"signer": lead.wallet, "signature": typed_signature(lead, wrong)}
        assert lead.post(f"/agreements/{candidate['id']}/signatures", body).status_code == 422
    wrong = copy.deepcopy(candidate["typedData"])
    wrong["message"]["manifestHash"] = "0x" + "aa" * 32
    assert (
        lead.post(
            f"/agreements/{candidate['id']}/signatures",
            {
                "signer": lead.wallet,
                "signature": typed_signature(lead, wrong),
            },
        ).status_code
        == 422
    )
    stranger = sign_in(api, "not-party@example.com")
    assert stranger.get(f"/agreements/{candidate['id']}/activation").status_code == 404
    assert stranger.get(f"/projects/{project['id']}/agreements").status_code == 404


def test_freeze_race_and_immutable_candidate_payloads(api):
    people, _, project = setup_team(api)
    lead = people[0]
    body = {"baseVersion": "0", "manifest": manifest_for(project, people)}

    def attempt(_):
        with TestClient(api, base_url="http://localhost") as client:
            client.cookies.update(lead.client.cookies)
            return client.post(
                f"/api/v1/projects/{project['id']}/agreements/freeze",
                json=body,
                headers={"Origin": ORIGIN, "X-CSRF-Token": lead.csrf},
            )

    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(attempt, range(2)))
    assert sorted(r.status_code for r in responses) == [201, 409]
    candidate = next(r.json() for r in responses if r.status_code == 201)
    assert (
        lead.put(f"/projects/{project['id']}/parties", {"parties": project["parties"]}).status_code
        == 409
    )
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            update(AgreementCandidate)
            .where(AgreementCandidate.id == UUID(candidate["id"]))
            .values(manifest_hash="0x" + "ff" * 32)
        )
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(update(AgreementTerm).values(leaf_hash="0x" + "ff" * 32))
    history = lead.get(f"/projects/{project['id']}/agreements").json()["items"]
    assert len(history) == 1 and history[0]["manifestHash"] == candidate["manifestHash"]


def test_c01_expired_retry_gets_new_candidate_id_preserving_old_signatures(api):
    people, _, project = setup_team(api)
    lead = people[0]
    manifest = manifest_for(project, people)
    old = freeze(lead, project, manifest).json()
    old_signature = typed_signature(lead, old["typedData"])
    assert (
        lead.post(
            f"/agreements/{old['id']}/signatures",
            {"signer": lead.wallet, "signature": old_signature},
        ).status_code
        == 200
    )
    api.state.registry.timestamp = int(manifest["signDeadline"])
    replacement = manifest_for(project, people, api.state.registry.timestamp)
    new = freeze(lead, project, replacement)
    assert new.status_code == 201, new.text
    new = new.json()
    assert old["id"] != new["id"] and old["version"] == new["version"] == "1"
    assert (
        lead.post(
            f"/agreements/{new['id']}/signatures",
            {"signer": lead.wallet, "signature": old_signature},
        ).status_code
        == 422
    )
    history = lead.get(f"/projects/{project['id']}/agreements").json()["items"]
    stale = next(c for c in history if c["id"] == old["id"])
    assert stale["status"] == "STALE" and stale["manifestHash"] == old["manifestHash"]
    assert len(stale["signatures"]) == 1


@pytest.mark.parametrize(
    "field,value",
    [
        ("chainId", "1"),
        ("registry", "0x" + "aa" * 20),
        ("escrow", "0x" + "aa" * 20),
        ("title", "Another project"),
    ],
)
def test_manifest_must_match_project_deployment(api, field, value):
    people, _, project = setup_team(api)
    manifest = manifest_for(project, people)
    manifest[field] = value
    response = freeze(people[0], project, manifest)
    assert response.status_code == 422, response.text


def test_revoked_wallet_nonlead_and_stale_base_cannot_freeze_or_sign(api):
    people, _, project = setup_team(api)
    lead, second = people[:2]
    manifest = manifest_for(project, people)
    assert freeze(second, project, manifest).status_code == 403
    assert freeze(lead, project, manifest, "1").status_code == 409
    candidate = freeze(lead, project, manifest).json()
    with Session(api.state.engine) as db, db.begin():
        wallet = db.scalar(select(WalletLink).where(WalletLink.address == second.wallet))
        from datetime import UTC, datetime

        wallet.revoked_at = datetime.now(UTC)
    assert (
        second.post(
            f"/agreements/{candidate['id']}/signatures",
            {
                "signer": second.wallet,
                "signature": typed_signature(second, candidate["typedData"]),
            },
        ).status_code
        == 422
    )


def fake_activation(api, candidate, manifest):
    api.state.registry.receipt = {
        "blockNumber": 100,
        "blockHash": "0x" + "cc" * 32,
        "active": {
            "version": int(manifest["version"]),
            "client": manifest["client"],
            "contributors": manifest["contributors"],
            "resolver": manifest["resolver"],
        },
    }
    api.state.registry.version = int(manifest["version"])
    api.state.registry.previous = candidate["manifestHash"]


def test_confirmed_version_link_roles_and_unique_activated_pair(api):
    people, _, project = setup_team(api)
    lead = people[0]
    manifest = manifest_for(project, people)
    one = freeze(lead, project, manifest).json()
    fake_activation(api, one, manifest)  # Explicit unit double; real receipts tested separately.
    response = lead.post(f"/agreements/{one['id']}/confirm", {"txHash": "0x" + "aa" * 32})
    assert response.status_code == 200 and response.json()["status"] == "confirmed"
    assert lead.get(f"/projects/{project['id']}").json()["activeVersion"] == "1"
    assert (
        lead.put(f"/projects/{project['id']}/parties", {"parties": project["parties"]}).status_code
        == 409
    )
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            text("UPDATE project_parties SET role='RESOLVER' WHERE project_id=:p"),
            {"p": UUID(project["id"])},
        )
    changed = copy.deepcopy(manifest)
    changed["version"] = "2"
    changed["prevHash"] = one["manifestHash"]
    changed["milestones"][0]["allocations"][0]["amount"] = "1"
    assert freeze(lead, project, changed, "1").status_code == 422
    changed = copy.deepcopy(manifest)
    changed["version"] = "2"
    changed["prevHash"] = one["typedDigest"]
    assert freeze(lead, project, changed, "1").status_code == 422
    changed["prevHash"] = one["manifestHash"]
    # Old immutable milestone deadlines may have passed when prospective work is added.
    api.state.registry.timestamp = int(manifest["milestones"][0]["submissionDeadline"]) + 1
    changed["signDeadline"] = str(api.state.registry.timestamp + 600)
    new_milestone = copy.deepcopy(changed["milestones"][0])
    new_milestone["milestoneId"] = "0x" + "02" * 32
    new_milestone["submissionDeadline"] = str(api.state.registry.timestamp + 86400)
    changed["milestones"].append(new_milestone)
    two = freeze(lead, project, changed, "1")
    assert two.status_code == 201, two.text
    two = two.json()
    fake_activation(api, two, changed)
    assert (
        lead.post(f"/agreements/{two['id']}/confirm", {"txHash": "0x" + "bb" * 32}).status_code
        == 200
    )
    with Session(api.state.engine) as db:
        rows = db.scalars(select(AgreementCandidate).order_by(AgreementCandidate.version)).all()
        assert [r.status for r in rows] == ["SUPERSEDED", "ACTIVE"]
        clone = {c.name: getattr(rows[0], c.name) for c in AgreementCandidate.__table__.columns}
        clone["id"] = uuid4()
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(AgreementCandidate.__table__.insert().values(**clone))
