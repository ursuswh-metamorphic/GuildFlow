"""Actual PostgreSQL/ACL with explicit RPC doubles; no public transaction claims."""

import copy
from concurrent.futures import ThreadPoolExecutor
from uuid import UUID

import pytest
from conftest import ORIGIN, sign_in
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from test_settlement_api import HASH, submitted
from test_settlement_api import local_case as local_case

from app.core.errors import APIError
from app.settlement.models import ChainEvent, TransactionBroadcast, TransactionIntent

NEW = "0x" + "ef" * 32
THIRD = "0x" + "12" * 32


@pytest.fixture
def pending(api, local_case):
    people, project, state = local_case
    lead = people[0]
    intent = submitted(lead, project, state)
    state["tx"].update(nonce="0x7", blockNumber=None, blockHash=None)
    state["transactions"] = {
        HASH: state["tx"],
        NEW: {**state["tx"], "hash": NEW},
        THIRD: {**state["tx"], "hash": THIRD},
    }
    state["receipts"] = {HASH: None, NEW: None, THIRD: None}
    state["mined"] = {**state["receipt"], "transactionHash": NEW}
    base = api.state.registry.rpc

    def response(method, params):
        if method == "eth_getTransactionByHash":
            return state["transactions"].get(params[0])
        if method == "eth_getTransactionReceipt":
            return state["receipts"].get(params[0])
        return base(method, params)

    api.state.registry.rpc = response
    first = lead.post(f"/tx-intents/{intent['id']}/broadcast", {"txHash": HASH})
    assert first.status_code == 200, first.text
    assert first.json()["status"] == "PENDING"
    return people, project, state, first.json()


def replace(person, intent, tx_hash=NEW):
    return person.post(f"/tx-intents/{intent['id']}/replacement", {"txHash": tx_hash})


def test_replacement_pending_confirmed_idempotent_history_and_original_payload(api, pending):
    people, _, state, intent = pending
    lead = people[0]
    result = replace(lead, intent)
    assert result.status_code == 200, result.text
    value = result.json()
    assert value["status"] == "PENDING" and value["txHash"] == NEW
    assert value["transaction"] == intent["transaction"]
    assert value["broadcasts"] == [
        {"txHash": HASH, "nonce": "7", "replacesHash": None},
        {"txHash": NEW, "nonce": "7", "replacesHash": HASH},
    ]
    assert replace(lead, intent).json() == value
    assert lead.post(f"/tx-intents/{intent['id']}/broadcast", {"txHash": HASH}).status_code == 409
    state["transactions"][HASH] = None  # evicted from the RPC mempool; history stays immutable
    state["receipts"][NEW] = state["mined"]
    confirmed = lead.get(f"/tx-intents/{intent['id']}")
    assert confirmed.status_code == 200 and confirmed.json()["status"] == "CONFIRMED"
    assert replace(lead, intent).json() == confirmed.json()
    assert replace(lead, intent, THIRD).status_code == 409
    with Session(api.state.engine) as db:
        assert len(list(db.scalars(select(TransactionBroadcast)))) == 2
        assert len(list(db.scalars(select(ChainEvent)))) == 1


def test_replacement_can_be_verified_after_original_disappears(api, pending):
    people, _, state, intent = pending
    state["transactions"][HASH] = None
    assert people[0].get(f"/tx-intents/{intent['id']}").json()["status"] == "UNKNOWN"
    state["receipts"][NEW] = state["mined"]
    result = replace(people[0], intent)
    assert result.status_code == 200, result.text
    assert result.json()["status"] == "CONFIRMED"


@pytest.mark.parametrize(
    "field,value",
    [
        ("from", "0x" + "11" * 20),
        ("to", "0x" + "22" * 20),
        ("input", "0xdeadbeef"),
        ("value", "0x1"),
        ("chainId", "0xabe5"),
        ("chainId", None),
        ("nonce", "0x8"),
        ("nonce", None),
        ("nonce", "0x00"),
        ("nonce", "0x10000000000000000"),
        ("hash", THIRD),
    ],
)
def test_replacement_scope_nonce_or_cancellation_tamper_is_atomic(api, pending, field, value):
    people, _, state, intent = pending
    state["transactions"][NEW][field] = value
    result = replace(people[0], intent)
    assert result.status_code in {409, 503}, result.text
    with Session(api.state.engine) as db:
        row = db.get(TransactionIntent, UUID(intent["id"]))
        assert row.tx_hash == HASH and row.status == "PENDING"
        assert len(list(db.scalars(select(TransactionBroadcast)))) == 1
        assert len(list(db.scalars(select(ChainEvent)))) == 0


@pytest.mark.parametrize("mined", ["successful", "reverted", "block_without_receipt"])
def test_mined_original_must_be_reconciled_first(api, pending, mined):
    people, _, state, intent = pending
    if mined == "block_without_receipt":
        state["transactions"][HASH]["blockNumber"] = "0xa"
    else:
        state["receipts"][HASH] = {
            "transactionHash": HASH,
            "status": "0x1" if mined == "successful" else "0x0",
        }
    assert replace(people[0], intent).status_code == 409


def test_unavailable_rpc_or_unknown_replacement_preserves_binding(api, pending):
    people, _, state, intent = pending
    state["transactions"][NEW] = None
    assert replace(people[0], intent).status_code == 409
    original = api.state.registry.rpc

    def unavailable(*args):
        raise APIError(503, "RPC_UNAVAILABLE", "Unavailable")

    api.state.registry.rpc = unavailable
    assert replace(people[0], intent).status_code == 503
    api.state.registry.rpc = original
    assert people[0].get(f"/tx-intents/{intent['id']}").json()["txHash"] == HASH


def test_replacement_actor_csrf_scope_and_revoked_wallet(api, pending):
    people, _, _, intent = pending
    lead = people[0]
    assert replace(people[1], intent).status_code == 403
    outsider = sign_in(api, "replacement-outsider@example.com")
    assert replace(outsider, intent).status_code == 404
    url = f"/api/v1/tx-intents/{intent['id']}/replacement"
    assert (
        lead.client.post(url, json={"txHash": NEW}, headers={"Origin": ORIGIN}).status_code == 403
    )
    binding = lead.get("/me").json()["wallets"][0]["id"]
    revoked = lead.client.delete(
        "/api/v1/wallets/" + binding,
        headers={"Origin": ORIGIN, "X-CSRF-Token": lead.csrf},
    )
    assert revoked.status_code in {200, 204}, revoked.text
    unbound = replace(lead, intent)
    assert unbound.status_code == 422
    assert unbound.json()["code"] == "WALLET_NOT_BOUND"


def test_legacy_unknown_nonce_fails_closed(api, local_case):
    people, _, state = local_case
    lead = people[0]
    intent = submitted(lead, local_case[1], state)
    state["receipt"] = None
    assert lead.post(f"/tx-intents/{intent['id']}/broadcast", {"txHash": HASH}).status_code == 200
    state["tx"] = None
    assert replace(lead, intent).status_code == 409


def test_broadcast_history_update_delete_nonce_and_sequence_are_db_guarded(api, pending):
    _, _, _, intent = pending
    statements = [
        "UPDATE tx_broadcasts SET nonce='8'",
        "DELETE FROM tx_broadcasts",
        "INSERT INTO tx_broadcasts(intent_id,tx_hash,nonce,position,replaces_hash) "
        "VALUES (:id,:hash,'8',2,:old)",
        "INSERT INTO tx_broadcasts(intent_id,tx_hash,nonce,position,replaces_hash) "
        "VALUES (:id,:hash,'7',3,:old)",
    ]
    for statement in statements:
        with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
            db.execute(text(statement), {"id": UUID(intent["id"]), "hash": NEW, "old": HASH})


def test_concurrent_speedups_are_serialized_without_a_history_fork(api, pending):
    people, _, _, intent = pending
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda h: replace(people[0], intent, h), [NEW, THIRD]))
    assert [r.status_code for r in responses] == [200, 200], [r.text for r in responses]
    value = people[0].get(f"/tx-intents/{intent['id']}").json()
    history = value["broadcasts"]
    assert len(history) == 3 and history[0]["txHash"] == HASH
    assert history[2]["replacesHash"] == history[1]["txHash"]
    assert value["txHash"] == history[2]["txHash"]
    assert replace(people[0], intent, history[1]["txHash"]).status_code == 409


def test_replacement_receipt_event_forgery_rolls_back_history(api, pending):
    people, _, state, intent = pending
    invalid = copy.deepcopy(state["mined"])
    invalid["logs"][0]["data"] = "0x" + "00" * 64
    state["receipts"][NEW] = invalid
    assert replace(people[0], intent).status_code == 409
    assert people[0].get(f"/tx-intents/{intent['id']}").json()["txHash"] == HASH
