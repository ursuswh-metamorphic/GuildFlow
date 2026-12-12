"""Heartbeat and bounded GitHub readback jobs. No signing or financial execution."""

import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime

from sqlalchemy import create_engine
from sqlalchemy.dialects.postgresql import insert

from app.agreements.chain import RegistryRPC
from app.core.config import get_settings
from app.core.db import load_models
from app.core.models import WorkerHeartbeat
from app.integrations.collector import process_one
from app.integrations.github import GithubClient
from app.intelligence.assessment import process_one as assess_one
from app.intelligence.service import process_one as analyze_one
from app.reconciliation.service import process_one as sync_one


def main() -> None:
    settings = get_settings()
    load_models()
    engine = create_engine(settings.database_url, pool_pre_ping=True)
    github = GithubClient(settings)
    rpc = RegistryRPC(settings)
    # One bounded advisory lane keeps provider latency out of heartbeat/chain indexing.
    analysis_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="advisory")
    analysis_future = None

    def advisory_one():
        return analyze_one(engine, settings, rpc) or assess_one(engine, settings, rpc)

    def heartbeat():
        with engine.begin() as conn:
            conn.execute(
                insert(WorkerHeartbeat)
                .values(
                    name="foundation",
                    observed_at=datetime.now(UTC),
                )
                .on_conflict_do_update(
                    index_elements=["name"],
                    set_={"observed_at": datetime.now(UTC)},
                )
            )

    while True:
        try:
            heartbeat()
        except Exception:
            print("Worker heartbeat failed; retrying in 10s", flush=True)
        try:
            for _ in range(5):
                if not process_one(engine, settings, github, heartbeat):
                    break
        except Exception:
            print("Evidence readback unavailable; durable jobs will retry", flush=True)
        try:
            for _ in range(2):
                heartbeat()
                if not sync_one(engine, rpc):
                    break
        except Exception:
            print(
                "Chain synchronization unavailable; persistent checkpoints will retry", flush=True
            )
        try:
            heartbeat()
            if analysis_future is None or analysis_future.done():
                if analysis_future is not None:
                    analysis_future.result()
                analysis_future = analysis_pool.submit(advisory_one)
        except Exception:
            print("Advisory analysis unavailable; inspect redacted job status", flush=True)
            analysis_future = None
        time.sleep(10)


if __name__ == "__main__":
    main()
