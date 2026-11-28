import asyncio
from datetime import UTC, datetime

import httpx
from sqlalchemy import create_engine, text

from app.core.config import Settings


def database_checks(settings: Settings) -> dict[str, bool]:
    engine = create_engine(settings.database_url, connect_args={"connect_timeout": 2})
    checks = {"database": False, "worker": False}
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            checks["database"] = True
            observed = conn.execute(
                text("SELECT observed_at FROM worker_heartbeats WHERE name = 'foundation'")
            ).scalar_one_or_none()
            if observed:
                age = (datetime.now(UTC) - observed).total_seconds()
                checks["worker"] = 0 <= age <= settings.worker_max_age_seconds
    except Exception:
        # No connection strings, provider messages or credentials in public health output.
        pass
    finally:
        engine.dispose()
    return checks


async def check_readiness(settings: Settings) -> dict[str, bool]:
    db_task = asyncio.to_thread(database_checks, settings)

    async def rpc_check() -> bool:
        try:
            async with httpx.AsyncClient(timeout=3, follow_redirects=False) as client:
                response = await client.post(
                    settings.rpc_url,
                    json={
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "eth_chainId",
                        "params": [],
                    },
                )
                response.raise_for_status()
                if int(response.json()["result"], 16) != settings.chain_id:
                    return False
                block = await client.post(
                    settings.rpc_url,
                    json={
                        "jsonrpc": "2.0",
                        "id": 2,
                        "method": "eth_getBlockByNumber",
                        "params": ["latest", False],
                    },
                )
                block.raise_for_status()
                timestamp = int(block.json()["result"]["timestamp"], 16)
                age = datetime.now(UTC).timestamp() - timestamp
                return -30 <= age <= settings.rpc_max_age_seconds
        except Exception:
            return False

    db, rpc = await asyncio.gather(db_task, rpc_check())
    return {**db, "rpc": rpc}
