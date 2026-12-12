"""Actual PostgreSQL aggregate/disabled-worker probe; no provider or chain calls."""

import json
import os
import time
from pathlib import Path
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session
from test_alignment_workflow import enqueue, prepare

from app.intelligence.assessment import process_one
from app.intelligence.models import AlignmentJob
from scripts.operational_snapshot import snapshot


def test_operator_aggregates_and_bounded_disabled_worker_throughput_do_not_disclose(api):
    people, _, base, _, _, consent = prepare(api)
    queued = enqueue(people[0], base, consent)
    assert queued.status_code == 202
    with Session(api.state.engine) as db, db.begin():
        original = db.get(AlignmentJob, UUID(queued.json()["id"]))
        fields = {
            column.name: getattr(original, column.name)
            for column in AlignmentJob.__table__.columns
            if column.name not in {"id", "request_hash"}
        }
        for _ in range(9):
            db.add(AlignmentJob(**fields, request_hash=uuid4().hex * 2))
    before = snapshot(api.state.engine)
    assert before["jobs"]["alignment"]["statusCounts"] == {"QUEUED": 10}
    api.state.settings.ai_enabled = False

    class NoNetworkProvider:
        trace = {"requests": 0}

        def complete(self, *_args):
            raise AssertionError("Disabled worker must never contact a provider")

    started = time.perf_counter()
    for _ in range(10):
        assert process_one(
            api.state.engine, api.state.settings, api.state.registry, NoNetworkProvider
        )
    assert not process_one(
        api.state.engine, api.state.settings, api.state.registry, NoNetworkProvider
    )
    elapsed = time.perf_counter() - started
    after = snapshot(api.state.engine)
    assert after["jobs"]["alignment"]["statusCounts"] == {"FAILED": 10}
    assert after["jobs"]["alignment"]["sampleProviderTotals"]["requests"] == 0
    serialized = json.dumps(after)
    for forbidden in ["PRIVATE RAW", "request_hash", "context_hash", "example.com", "sourceId"]:
        assert forbidden not in serialized
    with Session(api.state.engine) as db:
        assert all(row.result is None for row in db.scalars(select(AlignmentJob)))
    if destination := os.environ.get("GUILDFLOW_SYNTHETIC_WORKER_PROBE_OUTPUT"):
        Path(destination).write_text(
            json.dumps(
                {
                    "kind": "ACTUAL_SYNTHETIC_POSTGRES_DISABLED_WORKER_CONTROL_THROUGHPUT",
                    "fixtureJobs": 10,
                    "processedFailClosed": 10,
                    "providerCalls": 0,
                    "elapsedSeconds": elapsed,
                    "jobsPerSecond": 10 / elapsed,
                    "before": before,
                    "after": after,
                    "limit": "Disabled lane control throughput, not live inference throughput",
                },
                indent=2,
            )
            + "\n"
        )


def test_operator_failure_never_prints_connection_or_exception_details(monkeypatch, capsys):
    import pytest

    from scripts import operational_snapshot

    def unavailable():
        raise RuntimeError("postgres://private_password@host PRIVATE_SECRET_CANARY")

    monkeypatch.setattr("sys.argv", ["snapshot", "--allow-local-operator-aggregates"])
    monkeypatch.setattr(operational_snapshot, "get_settings", unavailable)
    with pytest.raises(SystemExit) as failed:
        operational_snapshot.main()
    assert failed.value.code == 1
    output = capsys.readouterr().out
    assert "PRIVATE_SECRET" not in output and "private_password" not in output
    assert json.loads(output)["detailsRedacted"] is True


def test_operator_trace_metrics_count_http_failures_and_exclude_private_fields(api):
    people, _, base, _, _, consent = prepare(api)
    accepted = enqueue(people[0], base, consent)
    with Session(api.state.engine) as db, db.begin():
        job = db.get(AlignmentJob, UUID(accepted.json()["id"]))
        job.status = "RUNNING"
    with Session(api.state.engine) as db, db.begin():
        job = db.get(AlignmentJob, UUID(accepted.json()["id"]))
        job.status = "FAILED"
        job.trace = {
            "requests": 2,
            "inputTokens": 123,
            "outputTokens": True,
            "latencyMs": -1,
            "privateField": "PRIVATE_TRACE_CANARY",
            "httpByStage": {
                "one": {"httpStatus": 200},
                "two": {"httpStatus": 429, "privateField": "PRIVATE_HTTP_CANARY"},
                "invalid": "not-an-observation",
            },
        }
    report = snapshot(api.state.engine)
    measured = report["jobs"]["alignment"]
    assert measured["sampleProviderHttpResponses"] == 2
    assert measured["sampleProviderHttpFailures"] == 1
    assert measured["sampleProviderHttpFailureRate"] == 0.5
    assert measured["sampleProviderTotals"] == {
        "requests": 2,
        "inputTokens": 123,
        "outputTokens": 0,
        "latencyMs": 0,
    }
    assert "CANARY" not in json.dumps(report)
