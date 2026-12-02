import json

import pytest

from scripts.verify_github_redelivery import GUID, REPOSITORY, choose_attempt, verified_attempt

URL = "https://synthetic-test.trycloudflare.com/api/v1/webhooks/github"


def attempt():
    return {
        "id": 3857291865795592192,
        "guid": GUID,
        "event": "pull_request",
        "repository_id": REPOSITORY,
        "redelivery": True,
        "url": URL,
        "delivered_at": "2026-12-02T06:04:55Z",
        "status_code": 202,
        "response": {"payload": json.dumps({"status": "Duplicate delivery already persisted."})},
    }


def test_attempt_id_is_not_delivery_guid_and_is_exported_losslessly():
    row = attempt()
    result = verified_attempt(row, URL)
    assert result["attemptId"] == "3857291865795592192"
    assert result["guid"] == GUID
    assert choose_attempt([row], excluded={str(row["id"])}) is None
    newer = {**row, "id": row["id"] + 1, "delivered_at": "2026-12-02T07:00:00Z"}
    assert choose_attempt([row, newer])["id"] == newer["id"]


@pytest.mark.parametrize(
    "field,value",
    [
        ("guid", "foreign"),
        ("repository_id", 1),
        ("url", "https://old.example"),
        ("status_code", 502),
        ("redelivery", False),
        ("event", "ping"),
    ],
)
def test_wrong_scope_old_receiver_or_failed_attempt_cannot_pass(field, value):
    row = attempt()
    row[field] = value
    with pytest.raises(RuntimeError):
        verified_attempt(row, URL)


def test_accepted_queue_status_does_not_prove_receiver_dedup():
    row = attempt()
    row["response"] = {"payload": '{"status":"Persisted"}'}
    with pytest.raises(RuntimeError, match="DEDUP"):
        verified_attempt(row, URL)
