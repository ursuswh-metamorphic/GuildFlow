"""Product review is an immutable dry-run boundary, never an executor authority."""

from copy import deepcopy
from types import SimpleNamespace
from uuid import UUID, uuid4

import pytest
from conftest import ORIGIN, setup_team, sign_in
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import APIError
from app.settlement import orchestration
from app.settlement.executor import Denied


def test_canonical_review_idempotency_acl_immutable_and_disabled_execute(api, monkeypatch):
    people, _, project = setup_team(api)
    lead = people[0]
    mid = "0x" + "01" * 32
    canonical = {
        "projectId": project["id"],
        "escrow": project["escrow"],
        "token": project["token"],
        "chainId": 31337,
        "confirmedBlock": 1,
        "blockHash": "0x" + "12" * 32,
        "advisoryOnly": True,
        "executionAuthorized": False,
        "items": [
            {
                "milestoneId": mid,
                "agreementVersion": "1",
                "payee": lead.wallet,
                "client": people[3].wallet,
                "payeeUnits": "800000",
                "refundUnits": "0",
            }
        ],
    }
    monkeypatch.setattr(orchestration, "recommend_claims", lambda *args: deepcopy(canonical))
    path = f"/projects/{project['id']}/execution-reviews"
    payload = {"milestoneId": mid, "payee": lead.wallet}
    key = str(uuid4())

    def request(body=payload):
        return lead.client.post(
            "/api/v1" + path,
            json=body,
            headers={"Origin": ORIGIN, "X-CSRF-Token": lead.csrf, "Idempotency-Key": key},
        )

    first = request()
    assert first.status_code == 201, first.text
    row = first.json()
    assert row["state"] == "AWAITING_AUTHORIZATION" and row["executionEnabled"] is False
    assert row["transactionIntent"] is None and row["mandate"] is None
    assert request().json()["id"] == row["id"]
    assert request({**payload, "payee": people[1].wallet}).status_code == 409
    assert lead.post(path + f"/{row['id']}/execute").json()["code"] == "PRODUCT_EXECUTOR_DISABLED"
    assert lead.get(path).json()[0]["id"] == row["id"]
    outsider = sign_in(api, "executor-review-outsider@example.com")
    assert outsider.get(path).status_code == 404
    assert outsider.post(path + f"/{row['id']}/execute").status_code == 404
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            text("UPDATE execution_reviews SET report='{}' WHERE id=:id"), {"id": UUID(row["id"])}
        )
    assert request({**payload, "calldata": "0xdead"}).status_code == 422


def test_noneligible_recommendation_creates_no_execution_request(api, monkeypatch):
    people, _, project = setup_team(api)
    monkeypatch.setattr(orchestration, "recommend_claims", lambda *args: {"items": []})
    path = f"/api/v1/projects/{project['id']}/execution-reviews"
    response = people[0].client.post(
        path,
        json={"milestoneId": "0x" + "01" * 32, "payee": people[0].wallet},
        headers={"Origin": ORIGIN, "X-CSRF-Token": people[0].csrf, "Idempotency-Key": str(uuid4())},
    )
    assert response.status_code == 409
    assert people[0].get(path.removeprefix("/api/v1")).json() == []


@pytest.mark.parametrize(
    "attack",
    [None, "recipient", "amount", "wrong-chain", "signature", "expired", "rpc-chain", "fee", "gas"],
)
def test_signed_mandate_simulation_is_bounded_and_never_sends(monkeypatch, attack):
    from test_executor import Chain, mandate, signed

    m = mandate()
    chain = Chain(m)
    calls = []

    def rpc(method, params):
        calls.append(method)
        assert method not in {
            "eth_sendTransaction",
            "eth_sendRawTransaction",
            "personal_unlockAccount",
        }
        if method == "eth_gasPrice" and attack == "fee":
            return hex(m.maxGasPrice + 1)
        if method == "eth_estimateGas" and attack == "gas":
            return hex(m.maxGas + 1)
        if method == "eth_chainId" and attack == "rpc-chain":
            return hex(44005)
        return chain(method, params)

    project = SimpleNamespace(
        id=uuid4(),
        chain_id=31337,
        chain_project_id=m.projectId,
        registry_address=m.registry,
        escrow_address=m.escrow,
        evidence_address=m.evidence,
        token_address=m.token,
    )
    client = SimpleNamespace(wallet_address=m.principal, user_id=uuid4())
    db = SimpleNamespace(scalar=lambda _: client)
    monkeypatch.setattr(orchestration, "require_wallet", lambda *args: None)
    item = {
        "milestoneId": m.milestoneId,
        "payee": m.payee,
        "client": m.client,
        "agreementVersion": "1",
        "payeeUnits": str(m.award),
        "refundUnits": "0",
    }
    if attack == "recipient":
        item["payee"] = "0x" + "ff" * 20
    elif attack == "amount":
        item["payeeUnits"] = "1"
    elif attack == "wrong-chain":
        project.chain_id = 44005
    elif attack == "expired":
        m = m.model_copy(update={"issuedAt": m.issuedAt - 8000, "expiresAt": m.expiresAt - 8000})
    signature = "0x" + (signed(m) if attack != "signature" else "ab" * 65)
    envelope = orchestration.SignedMandate.model_validate(
        {"document": m.model_dump(mode="json"), "signature": signature}
    )
    if attack:
        with pytest.raises((APIError, Denied)):
            orchestration.validate_mandate(
                envelope, project, item, None, db, SimpleNamespace(rpc=rpc)
            )
    else:
        reviewed, transaction = orchestration.validate_mandate(
            envelope, project, item, None, db, SimpleNamespace(rpc=rpc)
        )
        assert reviewed["journalVerified"] is False and transaction["to"] == m.escrow
        assert transaction["from"] == m.executor and reviewed["amountCap"] == "2000000"
        assert reviewed["authorizationRemaining"] == "NOT_RESERVED_BY_THIS_REVIEW"
    assert chain.sent == 0
