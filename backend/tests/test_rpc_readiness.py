import asyncio
import json
from datetime import UTC, datetime

import httpx
import pytest

from app.core.config import Settings
from app.core.readiness import check_readiness


@pytest.mark.parametrize(
    "chain,age,broken,expected",
    [
        (31337, 0, False, True),
        (1, 0, False, False),
        (31337, 600, False, False),
        (31337, -600, False, False),
        (31337, 0, True, False),
    ],
)
def test_rpc_requires_right_chain_and_fresh_block(monkeypatch, chain, age, broken, expected):
    def handler(request):
        if broken:
            return httpx.Response(503)
        method = json.loads(request.content)["method"]
        result = (
            hex(chain)
            if method == "eth_chainId"
            else {
                "timestamp": hex(int(datetime.now(UTC).timestamp()) - age),
            }
        )
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": result})

    original = httpx.AsyncClient
    monkeypatch.setattr(
        "app.core.readiness.database_checks", lambda _: {"database": True, "worker": True}
    )
    monkeypatch.setattr(
        "app.core.readiness.httpx.AsyncClient",
        lambda **kwargs: original(transport=httpx.MockTransport(handler), **kwargs),
    )
    assert asyncio.run(check_readiness(Settings()))["rpc"] == expected
