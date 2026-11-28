import os
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine, text

from app.core.config import Settings
from app.core.readiness import database_checks


@pytest.mark.skipif(
    not os.getenv("GUILDFLOW_TEST_DATABASE_URL"), reason="PostgreSQL not configured"
)
def test_worker_freshness_with_real_postgres():
    settings = Settings(database_url=os.environ["GUILDFLOW_TEST_DATABASE_URL"])
    engine = create_engine(settings.database_url)
    try:
        for delta, expected in [(0, True), (-120, False), (120, False)]:
            with engine.begin() as conn:
                conn.execute(
                    text("""
                    INSERT INTO worker_heartbeats(name, observed_at) VALUES ('foundation', :now)
                    ON CONFLICT(name) DO UPDATE SET observed_at = EXCLUDED.observed_at
                """),
                    {"now": datetime.now(UTC) + timedelta(seconds=delta)},
                )
            assert database_checks(settings) == {"database": True, "worker": expected}
    finally:
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM worker_heartbeats WHERE name='foundation'"))
        engine.dispose()
