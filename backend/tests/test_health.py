from fastapi.testclient import TestClient

from app.main import create_app


def test_liveness_does_not_imply_payments_ready():
    with TestClient(create_app()) as client:
        assert client.get("/health/live").json() == {"status": "live"}


def test_ready_fails_closed_and_does_not_leak_provider_details(monkeypatch):
    async def degraded(_):
        return {"database": True, "worker": False, "rpc": False}

    monkeypatch.setattr("app.main.check_readiness", degraded)
    with TestClient(create_app()) as client:
        response = client.get("/health/ready")
        assert response.status_code == 503
        assert response.json() == {
            "status": "degraded",
            "checks": {
                "database": True,
                "worker": False,
                "rpc": False,
            },
        }


def test_ready_requires_every_dependency(monkeypatch):
    async def ready(_):
        return {"database": True, "worker": True, "rpc": True}

    monkeypatch.setattr("app.main.check_readiness", ready)
    with TestClient(create_app()) as client:
        assert client.get("/health/ready").status_code == 200


def test_strict_cors():
    with TestClient(create_app()) as client:
        response = client.get("/health/live", headers={"Origin": "https://untrusted.example"})
        assert "access-control-allow-origin" not in response.headers
