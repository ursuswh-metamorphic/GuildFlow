"""API role/idempotency/receipt tests with explicit RPC fixtures; no chain tx claims."""

from uuid import UUID, uuid4

import pytest
from conftest import ORIGIN, setup_team, sign_in
from eth_abi import encode
from eth_hash.auto import keccak
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.settlement import chain, service
from app.settlement.models import ChainEvent, TransactionIntent

HASH = "0x" + "ab" * 32
BLOCK = "0x" + "cd" * 32
ROOT = "0x" + "11" * 32
MID = "0x" + "01" * 32


@pytest.fixture
def local_case(api, monkeypatch):
    people, _, project = setup_team(api)
    rpc = api.state.registry
    rpc.settings = api.state.settings
    state = {"tx": None, "receipt": None, "blockHash": BLOCK, "trancheRoot": ROOT}
    rpc.call = lambda *args, **kwargs: [
        (
            72000000,
            5000,
            2,
            bytes.fromhex(state["trancheRoot"][2:]),
            1796000000,
            0,
            0,
            0,
            bytes(32),
            bytes(32),
            False,
            0,
            0,
        )
    ]
    rpc.head = lambda: {"number": "0xb", "timestamp": hex(rpc.timestamp)}

    def response(method, params):
        if method == "eth_call":
            return "0x"
        if method == "eth_estimateGas":
            return "0x493e0"
        if method == "eth_getTransactionByHash":
            return state["tx"]
        if method == "eth_getTransactionReceipt":
            return state["receipt"]
        if method == "eth_getBlockByNumber":
            return {"hash": state["blockHash"]}
        raise AssertionError(method)

    rpc.rpc = response
    # Contract identity checks have dedicated adapter tests and real Anvil E2E below.
    monkeypatch.setattr(chain, "deployment", lambda *args: None)
    return people, project, state


def prepare(person, project, body, key=None):
    return person.client.post(
        f"/api/v1/projects/{project['id']}/tx-intents",
        json=body,
        headers={
            "Origin": ORIGIN,
            "X-CSRF-Token": person.csrf,
            "Idempotency-Key": key or uuid4().hex,
        },
    )


def submitted(person, project, state):
    response = prepare(person, project, {"action": "SUBMIT", "milestoneId": MID, "root": ROOT})
    assert response.status_code == 201, response.text
    intent = response.json()
    tx = intent["transaction"]
    state["tx"] = {
        "hash": HASH,
        "from": tx["expectedFrom"],
        "to": tx["to"],
        "input": tx["data"],
        "value": "0x0",
        "chainId": "0x7a69",
    }
    state["receipt"] = {
        "transactionHash": HASH,
        "to": tx["to"],
        "status": "0x1",
        "blockNumber": "0xa",
        "blockHash": BLOCK,
        "logs": [
            {
                "address": tx["to"],
                "logIndex": "0x0",
                "topics": [
                    "0x"
                    + keccak(b"EvidenceSubmitted(bytes32,bytes32,address,bytes32,uint256)").hex(),
                    project["chainProjectId"],
                    MID,
                    chain.address_topic(person.wallet),
                ],
                "data": "0x"
                + encode(["bytes32", "uint256"], [bytes.fromhex(ROOT[2:]), 1796000000]).hex(),
            }
        ],
    }
    return intent


def test_intent_exact_idempotency_acl_and_immutable_payload(api, local_case):
    people, project, state = local_case
    lead = people[0]
    key = uuid4().hex
    body = {"action": "SUBMIT", "milestoneId": MID, "root": ROOT}
    first = prepare(lead, project, body, key)
    assert first.status_code == 201, first.text
    second = prepare(lead, project, body, key)
    assert second.json() == first.json()
    with Session(api.state.engine) as db:
        db.execute(text("SET LOCAL TIME ZONE 'Asia/Ho_Chi_Minh'"))
        stored = db.get(TransactionIntent, UUID(first.json()["id"]))
        assert service.intent_view(db, stored)["expiresAt"] == first.json()["expiresAt"]
        assert first.json()["expiresAt"].endswith("+00:00")
    assert prepare(lead, project, dict(body, root="0x" + "22" * 32), key).status_code == 409
    assert prepare(lead, project, body, "short").status_code == 422
    assert prepare(lead, project, dict(body, awardPayeeUnits="1")).status_code == 422
    outsider = sign_in(api, "intent-outsider@example.com")
    assert outsider.get(f"/tx-intents/{first.json()['id']}").status_code == 404
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            text("UPDATE tx_intents SET transaction='{}' WHERE id=:id"),
            {"id": UUID(first.json()["id"])},
        )


@pytest.mark.parametrize(
    "action", ["FUND", "APPROVE_TOKEN", "ACCEPT", "RESOLVE", "DISPUTE", "SUBMIT"]
)
def test_intent_actor_rules_before_financial_action(api, local_case, action):
    people, project, state = local_case
    lead, second, _, client, resolver = people
    body = {"action": action, "milestoneId": MID}
    person = lead
    if action == "ACCEPT":
        body["payee"] = lead.wallet
    if action == "RESOLVE":
        body.update(payee=lead.wallet, awardPayeeUnits="1", decisionHash=ROOT)
    if action == "DISPUTE":
        body.update(payee=second.wallet, reasonHash=ROOT)
    if action == "SUBMIT":
        person = client
        body["root"] = ROOT
    assert prepare(person, project, body).status_code == 403


def test_pending_unknown_confirmed_and_actual_receipt_event_storage(api, local_case):
    people, project, state = local_case
    lead = people[0]
    intent = submitted(lead, project, state)
    receipt = state["receipt"]
    state["receipt"] = None
    result = lead.post(f"/tx-intents/{intent['id']}/broadcast", {"txHash": HASH})
    assert result.status_code == 200 and result.json()["status"] == "PENDING"
    state["receipt"] = receipt
    confirmed = lead.post(f"/tx-intents/{intent['id']}/broadcast", {"txHash": HASH})
    assert confirmed.status_code == 200 and confirmed.json()["status"] == "CONFIRMED", (
        confirmed.text
    )
    assert (
        lead.post(f"/tx-intents/{intent['id']}/broadcast", {"txHash": HASH}).json()["status"]
        == "CONFIRMED"
    )
    with Session(api.state.engine) as db:
        events = list(db.scalars(select(ChainEvent)))
        assert len(events) == 1 and events[0].event_name == "EvidenceSubmitted"
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(text("UPDATE chain_events SET decoded='{}'"))


@pytest.mark.parametrize(
    "attack",
    [
        "sender",
        "target",
        "calldata",
        "chain",
        "value",
        "removed",
        "event_scope",
        "event_root",
        "missing_event",
        "state_root",
    ],
)
def test_adversarial_broadcast_never_confirms(api, local_case, attack):
    people, project, state = local_case
    lead = people[0]
    intent = submitted(lead, project, state)
    tx = state["tx"]
    log = state["receipt"]["logs"][0]
    if attack == "sender":
        tx["from"] = people[1].wallet
    elif attack == "target":
        tx["to"] = project["registry"]
    elif attack == "calldata":
        tx["input"] = "0xdeadbeef"
    elif attack == "chain":
        tx["chainId"] = "0xabe5"
    elif attack == "value":
        tx["value"] = "0x1"
    elif attack == "removed":
        log["removed"] = True
    elif attack == "event_scope":
        log["topics"][2] = "0x" + "ff" * 32
    elif attack == "event_root":
        log["data"] = "0x" + "00" * 64
    elif attack == "missing_event":
        state["receipt"]["logs"] = []
    elif attack == "state_root":
        state["trancheRoot"] = "0x" + "99" * 32
    response = lead.post(f"/tx-intents/{intent['id']}/broadcast", {"txHash": HASH})
    assert response.status_code == 409, response.text
    with Session(api.state.engine) as db:
        assert db.get(TransactionIntent, UUID(intent["id"])).status == "PREPARED"
        assert len(list(db.scalars(select(ChainEvent)))) == 0


def test_reverted_and_reorg_disappearance_fail_closed(api, local_case):
    people, project, state = local_case
    lead = people[0]
    intent = submitted(lead, project, state)
    state["receipt"]["status"] = "0x0"
    assert (
        lead.post(f"/tx-intents/{intent['id']}/broadcast", {"txHash": HASH}).json()["status"]
        == "REVERTED"
    )
    state["receipt"]["status"] = "0x1"
    assert (
        lead.post(f"/tx-intents/{intent['id']}/broadcast", {"txHash": HASH}).json()["status"]
        == "CONFIRMED"
    )
    state["blockHash"] = "0x" + "ee" * 32
    state["tx"] = None
    result = lead.get(f"/tx-intents/{intent['id']}")
    assert result.status_code == 200 and result.json()["status"] == "REORGED"
    with Session(api.state.engine) as db:
        assert db.scalar(select(ChainEvent)).orphaned is True


def test_other_party_cannot_attach_broadcast_hash(api, local_case):
    people, project, state = local_case
    intent = submitted(people[0], project, state)
    assert (
        people[1].post(f"/tx-intents/{intent['id']}/broadcast", {"txHash": HASH}).status_code == 403
    )


def test_dispute_list_serializes_recorded_uuid(api, local_case, monkeypatch):
    from app.settlement.models import DisputeDocument

    people, project, _ = local_case
    lead = people[0]
    reason_id = uuid4()
    with Session(api.state.engine) as db, db.begin():
        db.add(
            DisputeDocument(
                id=reason_id,
                project_id=UUID(project["id"]),
                milestone_id=MID,
                payee=lead.wallet,
                kind="REASON",
                created_by=UUID(lead.user["id"]),
                canonical="{}",
                digest=HASH,
            )
        )
    tranche = {
        "payee": lead.wallet,
        "amount": "72000000",
        "fallbackPayeeBps": "5000",
        "state": "DISPUTED",
        "submissionRoot": ROOT,
        "submittedAt": "1796000000",
        "acceptedAt": "0",
        "disputedAt": "1796000010",
        "awardPayee": "0",
        "reasonHash": HASH,
        "decisionHash": "0x" + "00" * 32,
        "fallbackResolution": False,
        "paid": "0",
        "refunded": "0",
    }
    monkeypatch.setattr(
        chain,
        "settlement_snapshot",
        lambda *args: {
            "milestones": [{"milestoneId": MID, "tranches": [tranche]}],
            "confirmedBlock": 10,
            "blockHash": BLOCK,
        },
    )
    response = lead.get(f"/projects/{project['id']}/disputes")
    assert response.status_code == 200, response.text
    item = response.json()["items"][0]
    assert item["id"] == str(reason_id)
    assert item["reasonDocumentMissing"] is False
    outsider = sign_in(api, "outside-dispute@example.com")
    assert outsider.get(f"/projects/{project['id']}/disputes").status_code == 404
    path = f"/projects/{project['id']}/disputes/response-draft"
    body = {"milestoneId": MID, "payee": lead.wallet, "rationale": "Delivered the scoped tests."}
    response = lead.post(path, body)
    assert response.status_code == 201, response.text
    document = response.json()
    assert document["kind"] == "RESPONSE"
    assert document["hash"] == "0x" + keccak(document["canonicalDocument"].encode()).hex()
    assert HASH in document["canonicalDocument"]  # response binds the actual on-chain reason
    assert people[3].post(path, body).status_code == 201  # client may respond
    for person in [people[1], people[4]]:  # other payee and resolver cannot speak for this party
        assert person.post(path, body).status_code == 403
    assert lead.post(path, dict(body, awardPayeeUnits="1")).status_code == 422
    assert lead.post(path, dict(body, evidenceIds=["0x" + "ff" * 32])).status_code == 404
    query = f"/projects/{project['id']}/disputes/documents?milestoneId={MID}&payee={lead.wallet}"
    assert len(lead.get(query).json()["items"]) == 3
    assert outsider.get(query).status_code == 404
    assert outsider.post(path, body).status_code == 404
    tranche["state"] = "CLAIMED"
    assert lead.post(path, body).status_code == 409
