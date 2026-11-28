"""Foundation heartbeat only. No evidence ingestion or financial jobs yet."""

import time
from datetime import UTC, datetime

from sqlalchemy import create_engine
from sqlalchemy.dialects.postgresql import insert

from app.core.config import get_settings
from app.core.models import WorkerHeartbeat


def main() -> None:
    engine = create_engine(get_settings().database_url, pool_pre_ping=True)
    while True:
        try:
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
        except Exception:
            print("Worker heartbeat failed; retrying in 10s", flush=True)
        time.sleep(10)


if __name__ == "__main__":
    main()
