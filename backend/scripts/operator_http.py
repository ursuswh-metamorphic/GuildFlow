"""Loopback synthetic-demo SMTP authentication. Credentials stay in memory."""

import re
import time
from contextlib import contextmanager

import httpx


@contextmanager
def synthetic_session(email, origin="http://localhost:3001", mailpit="http://127.0.0.1:28025"):
    if origin not in {"http://localhost:3001", "http://localhost:3100"}:
        raise ValueError("Unapproved loopback application")
    if mailpit not in {"http://127.0.0.1:28025", "http://127.0.0.1:28026"}:
        raise ValueError("Unapproved loopback SMTP viewer")
    if not email.endswith("@example.com"):
        raise ValueError("Only synthetic demo identities")
    with httpx.Client(
        base_url=origin, headers={"Origin": origin}, timeout=30, follow_redirects=False
    ) as client:
        response = client.post("/api/v1/auth/login-request", json={"email": email})
        if response.status_code != 202:
            raise RuntimeError("SYNTHETIC_LOGIN_REQUEST_FAILED")
        token = None
        for _ in range(30):
            inbox = httpx.get(mailpit + "/api/v1/messages", timeout=10).json()
            for row in inbox.get("messages", []):
                if row["Subject"] != "GuildFlow sign-in code" or not any(
                    a["Address"].lower() == email for a in row["To"]
                ):
                    continue
                message = httpx.get(mailpit + "/api/v1/message/" + row["ID"], timeout=10).json()
                match = re.search(
                    r"\n\n([A-Za-z0-9_-]{43})\n\n", message["Text"].replace("\r\n", "\n")
                )
                if match:
                    token = match.group(1)
                    break
            if token:
                break
            time.sleep(0.2)
        if not token:
            raise RuntimeError("SYNTHETIC_SMTP_LOGIN_UNAVAILABLE")
        response = client.post("/api/v1/auth/login-verify", json={"token": token})
        if response.status_code != 200:
            raise RuntimeError("SYNTHETIC_LOGIN_VERIFY_FAILED")
        client.headers["X-CSRF-Token"] = response.json()["csrfToken"]
        try:
            yield client, response.json()["user"]
        finally:
            client.post("/api/v1/auth/logout")
