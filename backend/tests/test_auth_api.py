from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from conftest import ORIGIN, bind, sign_in
from eth_account import Account
from eth_account.messages import encode_defunct
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.crypto import sha256
from app.auth.models import LoginSession, LoginToken, WalletChallenge, WalletLink


def test_email_login_session_csrf_and_logout(api):
    person = sign_in(api, "CaseUser@example.com")
    assert person.user["email"] == "caseuser@example.com"
    session_cookie = person.client.cookies.get("guildflow_session")
    with Session(api.state.engine) as db:
        row = db.scalar(select(LoginSession))
        assert row.token_hash == sha256(session_cookie)
        assert row.token_hash != session_cookie
        token = db.scalar(select(LoginToken))
        assert token.used_at is not None
        assert token.token_hash != api.state.mailer.token(person.user["email"])
    assert person.get("/me").status_code == 200
    no_csrf = person.client.post(
        "/api/v1/guilds", json={"name": "Blocked"}, headers={"Origin": ORIGIN}
    )
    assert no_csrf.status_code == 403
    wrong_origin = person.client.post(
        "/api/v1/guilds",
        json={"name": "Blocked"},
        headers={"Origin": "https://attacker.example", "X-CSRF-Token": person.csrf},
    )
    assert wrong_origin.status_code == 403
    assert person.post("/auth/logout").status_code == 200
    assert person.get("/me").status_code == 401


def test_login_token_expiry_replay_and_no_enumeration(api):
    client = TestClient(api)
    for email in ["known@example.com", "new@example.com"]:
        response = client.post(
            "/api/v1/auth/login-request", json={"email": email}, headers={"Origin": ORIGIN}
        )
        assert response.status_code == 202
        assert "token" not in response.text.lower()
    code = api.state.mailer.token("known@example.com")
    with Session(api.state.engine) as db, db.begin():
        db.scalar(select(LoginToken).where(LoginToken.token_hash == sha256(code))).expires_at = (
            datetime.now(UTC) - timedelta(seconds=1)
        )
    assert (
        client.post(
            "/api/v1/auth/login-verify", json={"token": code}, headers={"Origin": ORIGIN}
        ).status_code
        == 401
    )
    person = sign_in(api, "known@example.com")
    used = api.state.mailer.token("known@example.com")
    assert (
        person.client.post(
            "/api/v1/auth/login-verify", json={"token": used}, headers={"Origin": ORIGIN}
        ).status_code
        == 401
    )


def test_only_one_concurrent_login_consumes_token(api):
    client = TestClient(api)
    client.post(
        "/api/v1/auth/login-request", json={"email": "race@example.com"}, headers={"Origin": ORIGIN}
    )
    token = api.state.mailer.token("race@example.com")

    def verify(_):
        with TestClient(api) as browser:
            return browser.post(
                "/api/v1/auth/login-verify", json={"token": token}, headers={"Origin": ORIGIN}
            ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(verify, range(2))) == [200, 401]


def test_login_rate_limit_is_persisted_and_origin_required(api):
    client = TestClient(api)
    assert (
        client.post("/api/v1/auth/login-request", json={"email": "rate@example.com"}).status_code
        == 403
    )
    codes = [
        client.post(
            "/api/v1/auth/login-request",
            json={"email": "rate@example.com"},
            headers={"Origin": ORIGIN},
        ).status_code
        for _ in range(6)
    ]
    assert codes == [202] * 5 + [429]
    for _ in range(30):
        assert (
            client.post(
                "/api/v1/auth/login-verify", json={"token": "x" * 43}, headers={"Origin": ORIGIN}
            ).status_code
            == 401
        )
    assert (
        client.post(
            "/api/v1/auth/login-verify", json={"token": "x" * 43}, headers={"Origin": ORIGIN}
        ).status_code
        == 429
    )


def test_secure_cookie_default_and_session_expiry(api):
    api.state.settings.allow_insecure_cookies = False
    client = TestClient(api, base_url="https://localhost")
    client.post(
        "/api/v1/auth/login-request",
        json={"email": "secure@example.com"},
        headers={"Origin": ORIGIN},
    )
    response = client.post(
        "/api/v1/auth/login-verify",
        json={"token": api.state.mailer.token("secure@example.com")},
        headers={"Origin": ORIGIN},
    )
    assert response.status_code == 200
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie and "secure" in cookie and "samesite=lax" in cookie
    with Session(api.state.engine) as db, db.begin():
        db.scalar(select(LoginSession)).expires_at = datetime.now(UTC) - timedelta(seconds=1)
    assert client.get("/api/v1/me").status_code == 401


def test_wallet_binding_single_use_and_unique_owner(api):
    first = sign_in(api, "first@example.com")
    wallet = bind(first)
    other = sign_in(api, "other@example.com", first.key)
    challenge = other.post("/wallets/challenge", {"chainId": 31337, "address": other.wallet}).json()
    signed = (
        "0x"
        + bytes(other.key.sign_message(encode_defunct(text=challenge["message"])).signature).hex()
    )
    response = other.post(
        "/wallets/verify",
        {"challengeId": challenge["id"], "message": challenge["message"], "signature": signed},
    )
    assert response.status_code == 409
    with Session(api.state.engine) as db:
        assert db.get(WalletLink, UUID(wallet["id"])).user_id == UUID(first.user["id"])
        used = db.scalar(
            select(WalletChallenge).where(WalletChallenge.user_id == UUID(first.user["id"]))
        )
        assert used.used_at is not None


@pytest.mark.parametrize(
    "alter", ["domain", "uri", "chain", "nonce", "signature", "session", "expired", "contract"]
)
def test_wallet_challenges_reject_scope_and_signature_attacks(api, alter):
    person = sign_in(api, "wallet@example.com")
    challenge = person.post(
        "/wallets/challenge", {"chainId": 31337, "address": person.wallet}
    ).json()
    original = challenge["message"]
    message = original
    if alter == "domain":
        message = message.replace("localhost:3000 wants", "attacker.example wants")
    elif alter == "uri":
        message = message.replace("URI: " + ORIGIN, "URI: https://attacker.example")
    elif alter == "chain":
        message = message.replace("Chain ID: 31337", "Chain ID: 1")
    elif alter == "nonce":
        message = message.replace("Nonce: ", "Nonce: extra")
    key = Account.create() if alter == "signature" else person.key
    signed = "0x" + bytes(key.sign_message(encode_defunct(text=message)).signature).hex()
    if alter == "session":
        person = sign_in(api, "wallet@example.com", person.key)
    elif alter == "expired":
        with Session(api.state.engine) as db, db.begin():
            db.get(WalletChallenge, UUID(challenge["id"])).expires_at = datetime.now(
                UTC
            ) - timedelta(seconds=1)
    elif alter == "contract":
        api.state.registry.contract_wallets.add(person.wallet)
    response = person.post(
        "/wallets/verify", {"challengeId": challenge["id"], "message": message, "signature": signed}
    )
    assert response.status_code in {401, 422}, response.text
    with Session(api.state.engine) as db:
        assert db.scalar(select(WalletLink)) is None


def test_wallet_replay_revocation_and_wrong_chain(api):
    person = sign_in(api, "replay@example.com")
    assert (
        person.post("/wallets/challenge", {"chainId": 1, "address": person.wallet}).status_code
        == 422
    )
    challenge = person.post(
        "/wallets/challenge", {"chainId": 31337, "address": person.wallet}
    ).json()
    signed = (
        "0x"
        + bytes(person.key.sign_message(encode_defunct(text=challenge["message"])).signature).hex()
    )
    payload = {"challengeId": challenge["id"], "message": challenge["message"], "signature": signed}
    bound = person.post("/wallets/verify", payload)
    assert bound.status_code == 200
    assert person.post("/wallets/verify", payload).status_code == 401
    response = person.client.delete(
        "/api/v1/wallets/" + bound.json()["id"],
        headers={"Origin": ORIGIN, "X-CSRF-Token": person.csrf},
    )
    assert response.status_code == 200
    assert person.get("/me").json()["wallets"] == []


def test_request_limits_and_error_redaction(api):
    client = TestClient(api)
    token = "SECRET_SHOULD_NOT_BE_ECHOED"
    invalid = client.post(
        "/api/v1/auth/login-verify", json={"token": token}, headers={"Origin": ORIGIN}
    )
    assert invalid.status_code == 422 and token not in invalid.text
    assert invalid.json()["requestId"]
    huge = client.post(
        "/api/v1/auth/login-request",
        content=b"x" * 262145,
        headers={"Origin": ORIGIN, "Content-Type": "application/json"},
    )
    assert huge.status_code == 413
