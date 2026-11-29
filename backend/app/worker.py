"""Heartbeat and bounded GitHub readback jobs. No signing or financial execution."""

import time
from datetime import UTC, datetime

from sqlalchemy import create_engine
from sqlalchemy.dialects.postgresql import insert

from app.core.config import get_settings
from app.core.db import load_models
from app.core.models import WorkerHeartbeat
from app.integrations.collector import process_one
from app.integrations.github import GithubClient


def main() -> None:
    settings = get_settings()
    load_models()
    engine = create_engine(settings.database_url, pool_pre_ping=True)
    github = GithubClient(settings)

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
        time.sleep(10)


if __name__ == "__main__":
    main()
