"""Real loopback HTTP/SMTP/Anvil smoke; ephemeral synthetic wallet, no funds or keys exported."""

import json
import re
from pathlib import Path
from uuid import uuid4

import httpx
from eth_account import Account
from eth_account.messages import encode_defunct


def main() -> None:
    email = f"runtime-{uuid4().hex}@example.com"
    wallet = Account.create()
    checks = {}
    with httpx.Client(
        base_url="http://127.0.0.1:8000",
        headers={"Origin": "http://localhost:3000"},
        timeout=15,
        follow_redirects=False,
    ) as client:
        ready = client.get("/health/ready")
        assert ready.status_code == 200
        checks["foundationReady"] = True
        assert client.post("/api/v1/auth/login-request", json={"email": email}).status_code == 202
        inbox = httpx.get("http://127.0.0.1:18025/api/v1/messages", timeout=5).json()
        message = next(m for m in inbox["messages"] if any(a["Address"] == email for a in m["To"]))
        delivered = httpx.get(
            f"http://127.0.0.1:18025/api/v1/message/{message['ID']}", timeout=5
        ).json()
        code = re.search(r"\n\n([A-Za-z0-9_-]{43})\n\n", delivered["Text"].replace("\r\n", "\n"))
        assert code
        signed_in = client.post("/api/v1/auth/login-verify", json={"token": code.group(1)})
        assert signed_in.status_code == 200
        client.headers["X-CSRF-Token"] = signed_in.json()["csrfToken"]
        checks["smtpLoginAndCookie"] = client.get("/api/v1/me").status_code == 200
        challenge = client.post(
            "/api/v1/wallets/challenge", json={"chainId": 31337, "address": wallet.address}
        )
        assert challenge.status_code == 200
        challenge = challenge.json()
        signature = (
            "0x" + wallet.sign_message(encode_defunct(text=challenge["message"])).signature.hex()
        )
        bound = client.post(
            "/api/v1/wallets/verify",
            json={
                "challengeId": challenge["id"],
                "message": challenge["message"],
                "signature": signature,
            },
        )
        assert bound.status_code == 200
        checks["realChainEOAWalletBinding"] = True
        guild = client.post("/api/v1/guilds", json={"name": "Synthetic HTTP smoke"})
        assert guild.status_code == 201
        project = client.post(
            f"/api/v1/guilds/{guild.json()['id']}/projects",
            json={
                "name": "Synthetic runtime draft",
                "chainId": 31337,
                "leadWalletAddress": wallet.address,
            },
        )
        assert project.status_code == 201
        data = project.json()
        assert data["registry"] and data["financialSummary"] is None
        assert client.get(f"/api/v1/projects/{data['id']}").status_code == 200
        checks["workspaceAndPrivateProject"] = True
        assert client.post("/api/v1/auth/logout").status_code == 200
        checks["logoutRevocation"] = client.get("/api/v1/me").status_code == 401
    assert all(checks.values())
    report = {
        "kind": "LOCAL_DOCKER_HTTP_SMTP_ANVIL_SMOKE",
        "synthetic": True,
        "status": "PASS",
        "chainId": 31337,
        "checks": checks,
        "registry": data["registry"],
        "transactions": [],
        "note": "Real loopback HTTP only; no funding or chain writes. "
        "One synthetic draft remains in the local database; test session revoked.",
    }
    target = Path(__file__).parents[2] / "docs/testing/registry-http-smoke.json"
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"kind": report["kind"], "status": "PASS", "checks": checks}))


if __name__ == "__main__":
    main()
