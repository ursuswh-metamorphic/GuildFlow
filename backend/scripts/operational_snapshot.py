"""Local operator aggregates only. No public endpoint, raw content or financial mutation."""

import argparse
import asyncio
import json
import time
from datetime import UTC, datetime

from sqlalchemy import create_engine, text

from app.core.config import get_settings
from app.core.readiness import check_readiness


def snapshot(engine):
    started = time.perf_counter()
    output = {"kind": "READ_ONLY_LOCAL_OPERATOR_AGGREGATES", "jobs": {}}
    with engine.connect() as connection:
        connection.execute(text("SET TRANSACTION READ ONLY"))
        connection.execute(text("SET LOCAL statement_timeout='2000ms'"))
        output["migration"] = connection.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar_one()
        for kind, table in [
            ("analysis", "ai_analysis_jobs"),
            ("alignment", "ai_alignment_jobs"),
        ]:
            counts = connection.execute(
                text(f"SELECT status,count(*) FROM {table} GROUP BY status")
            ).all()
            # A bounded newest sample, not an invented full-population latency metric.
            rows = connection.execute(
                text(
                    f"SELECT status,trace,created_at FROM {table} "
                    "ORDER BY created_at DESC LIMIT 1000"
                )
            ).all()
            numbers = {name: 0 for name in ["requests", "inputTokens", "outputTokens", "latencyMs"]}
            valid_traces = 0
            http_responses = http_failures = 0
            queue_ages = []
            now = datetime.now(UTC)
            for status, trace, created in rows:
                if status == "QUEUED":
                    queue_ages.append(max(0, (now - created).total_seconds()))
                if not isinstance(trace, dict):
                    continue
                valid_traces += 1
                stages = trace.get("httpByStage", {})
                if isinstance(stages, dict):
                    for observation in stages.values():
                        status_code = (
                            observation.get("httpStatus") if isinstance(observation, dict) else None
                        )
                        if type(status_code) is int and 100 <= status_code < 600:
                            http_responses += 1
                            http_failures += status_code >= 400
                for name in numbers:
                    value = trace.get(name)
                    if type(value) is int and 0 <= value < 2**63:
                        numbers[name] += value
            count_map = {status: count for status, count in counts}
            output["jobs"][kind] = {
                "statusCounts": count_map,
                "sampleLimit": 1000,
                "sampleRows": len(rows),
                "traceRows": valid_traces,
                "sampleProviderTotals": numbers,
                "sampleProviderHttpResponses": http_responses,
                "sampleProviderHttpFailures": http_failures,
                "sampleProviderHttpFailureRate": (
                    http_failures / http_responses if http_responses else None
                ),
                "oldestSampleQueuedAgeSeconds": max(queue_ages, default=None),
                "terminalFailureRate": (
                    count_map.get("FAILED", 0)
                    / (count_map.get("FAILED", 0) + count_map.get("SUCCEEDED", 0))
                    if count_map.get("FAILED", 0) + count_map.get("SUCCEEDED", 0)
                    else None
                ),
            }
        for name, table in [
            ("webhookQueue", "webhook_inbox"),
            ("chainIndexer", "chain_sync"),
            ("settlementIntents", "tx_intents"),
        ]:
            output[name] = dict(
                connection.execute(
                    text(f"SELECT status,count(*) FROM {table} GROUP BY status")
                ).all()
            )
        output["snapshotStorage"] = {
            "records": connection.execute(text("SELECT count(*) FROM evidence_records")).scalar(),
            "shortCiphertexts": connection.execute(
                text(
                    "SELECT count(*) FROM evidence_records "
                    "WHERE octet_length(snapshot_ciphertext)<28"
                )
            ).scalar(),
            "failureTelemetry": "REDACTED_WORKER_OR_API_LOGS_NOT_PERSISTED_AS_ZERO",
        }
    output["aggregateQueryMs"] = round((time.perf_counter() - started) * 1000, 3)
    output["limits"] = [
        "Operator-wide aggregate, not a tenant API; no raw trace, identifiers or content emitted.",
        "Provider latency is reported HTTP latency, not end-to-end completion time.",
        "Queue ages/tokens use newest1000 per lane; historical counters may exceed this sample.",
        "Failure rate is terminal job failure, not a measured provider-only HTTP failure rate.",
        "Backup integrity requires separate private_backup/journal_admin verify commands.",
        "Indexer status and readiness must be checked together; neither proves payment finality.",
    ]
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-local-operator-aggregates", action="store_true", required=True)
    parser.parse_args()
    engine = None
    try:
        settings = get_settings()
        engine = create_engine(settings.database_url, connect_args={"connect_timeout": 2})
        output = snapshot(engine)
        output["readiness"] = asyncio.run(check_readiness(settings))
        print(json.dumps(output))
        if not all(output["readiness"].values()):
            raise SystemExit(2)
    except Exception:
        print(json.dumps({"kind": "OPERATIONAL_SNAPSHOT_UNAVAILABLE", "detailsRedacted": True}))
        raise SystemExit(1) from None
    finally:
        if engine is not None:
            engine.dispose()


if __name__ == "__main__":
    main()
