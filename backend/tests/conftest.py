import base64
import os
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from eth_account import Account
from eth_account.messages import encode_defunct
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.core.config import Settings
from app.main import create_app

ORIGIN = "http://localhost:3000"
CHAIN_RPC_URL = os.getenv("GUILDFLOW_TEST_RPC_URL", "http://127.0.0.1:8545")
_test_rpc = urlsplit(CHAIN_RPC_URL)
assert (
    _test_rpc.scheme == "http"
    and _test_rpc.hostname in {"127.0.0.1", "localhost"}
    and not _test_rpc.username
    and not _test_rpc.password
    and not _test_rpc.query
    and not _test_rpc.fragment
    and _test_rpc.path in {"", "/"}
), "Integration tests require an explicit loopback-only Anvil endpoint"


class Mailbox:
    def __init__(self):
        self.messages = []

    def send(self, recipient, subject, body):
        self.messages.append({"to": recipient, "subject": subject, "body": body})

    def token(self, email):
        message = next(m for m in reversed(self.messages) if m["to"] == email)
        return re.search(r"\n\n([A-Za-z0-9_-]{43})\n\n", message["body"]).group(1)


class FakeRegistry:
    """Explicit unit-test double. Real Anvil/SMTP integration has a separate test below."""

    def __init__(self):
        self.version = 0
        self.previous = "0x" + "00" * 32
        self.timestamp = 1796000000
        self.contract_wallets = set()
        self.receipt = None
        self.funded = {}

    def close(self):
        pass

    def funded_snapshot(self, project):
        return {
            "milestones": self.funded,
            "blockNumber": 1,
            "blockHash": "0x" + "11" * 32,
            "timestamp": self.timestamp,
        }

    def snapshot(self, project, confirmed=False):
        return {
            "version": self.version,
            "manifestHash": self.previous,
            "timestamp": self.timestamp,
            "blockNumber": 1,
        }

    def require_eoa(self, address):
        if address in self.contract_wallets:
            from app.core.errors import APIError

            raise APIError(422, "EOA_REQUIRED", "Contract wallet unsupported")

    def validate_token(self, project):
        pass

    def simulate(self, project, data, sender):
        return "300000"

    def confirmation(self, project, candidate, tx_hash):
        return self.receipt

    def verify_project_projection(self, db, project):
        pass


@pytest.fixture
def database_url():
    base = os.getenv("GUILDFLOW_TEST_DATABASE_URL")
    if not base:
        pytest.skip("Set GUILDFLOW_TEST_DATABASE_URL for real PostgreSQL API tests")
    schema = "guildflow_test_" + uuid4().hex
    assert re.fullmatch(r"guildflow_test_[0-9a-f]{32}", schema)
    admin = create_engine(base)
    with admin.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    url = make_url(base).update_query_dict({"options": f"-csearch_path={schema}"})
    engine = create_engine(url)
    cfg = Config(str(Path(__file__).parents[1] / "alembic.ini"))
    cfg.set_main_option("script_location", str(Path(__file__).parents[1] / "migrations"))
    with engine.begin() as connection:
        cfg.attributes["connection"] = connection
        command.upgrade(cfg, "head")
    engine.dispose()
    try:
        yield url.render_as_string(hide_password=False)
    finally:
        with admin.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        admin.dispose()


@pytest.fixture
def api(database_url):
    settings = Settings(
        database_url=database_url,
        rpc_url=CHAIN_RPC_URL,
        chain_id=31337,
        allow_insecure_cookies=True,
        registry_address="0x" + "44" * 20,
        registry_code_hash="0x" + "55" * 32,
        escrow_address="0x" + "66" * 20,
        token_address="0x" + "77" * 20,
        escrow_code_hash="0x" + "88" * 32,
        evidence_address="0x" + "99" * 20,
        evidence_code_hash="0x" + "aa" * 32,
        evidence_encryption_key=base64.b64encode(os.urandom(32)).decode(),
    )
    app = create_app(settings)
    app.state.mailer = Mailbox()
    app.state.registry = FakeRegistry()
    yield app
    app.state.github.close()
    app.state.registry.close()
    app.state.engine.dispose()


@dataclass
class Person:
    client: TestClient
    user: dict
    csrf: str
    key: object
    wallet: str

    def post(self, path, body=None):
        return self.client.post(
            "/api/v1" + path, json=body, headers={"Origin": ORIGIN, "X-CSRF-Token": self.csrf}
        )

    def put(self, path, body):
        return self.client.put(
            "/api/v1" + path, json=body, headers={"Origin": ORIGIN, "X-CSRF-Token": self.csrf}
        )

    def get(self, path):
        return self.client.get("/api/v1" + path)


def sign_in(app, email, account=None):
    client = TestClient(app, base_url="http://localhost")
    requested = client.post(
        "/api/v1/auth/login-request", json={"email": email}, headers={"Origin": ORIGIN}
    )
    assert requested.status_code == 202, requested.text
    token = app.state.mailer.token(email.casefold())
    response = client.post(
        "/api/v1/auth/login-verify", json={"token": token}, headers={"Origin": ORIGIN}
    )
    assert response.status_code == 200, response.text
    body = response.json()
    account = account or Account.create()
    return Person(client, body["user"], body["csrfToken"], account, account.address.lower())


def bind(person):
    challenge = person.post("/wallets/challenge", {"chainId": 31337, "address": person.wallet})
    assert challenge.status_code == 200, challenge.text
    body = challenge.json()
    signature = bytes(person.key.sign_message(encode_defunct(text=body["message"])).signature).hex()
    response = person.post(
        "/wallets/verify",
        {"challengeId": body["id"], "message": body["message"], "signature": "0x" + signature},
    )
    assert response.status_code == 200, response.text
    return response.json()


def setup_team(app):
    people = [sign_in(app, f"person{i}-{uuid4().hex[:8]}@example.com") for i in range(5)]
    for person in people:
        bind(person)
    lead, second, third, client, resolver = people
    guild = lead.post("/guilds", {"name": "Synthetic collective"}).json()
    project = lead.post(
        f"/guilds/{guild['id']}/projects",
        {
            "name": "Synthetic assistant",
            "chainId": 31337,
            "leadWalletAddress": lead.wallet,
        },
    )
    assert project.status_code == 201, project.text
    project = project.json()
    for person, role in [
        (second, "CONTRIBUTOR"),
        (third, "CONTRIBUTOR"),
        (client, "CLIENT"),
        (resolver, "RESOLVER"),
    ]:
        invite = lead.post(
            f"/guilds/{guild['id']}/invites",
            {
                "email": person.user["email"],
                "role": role,
                "projectId": project["id"],
            },
        )
        assert invite.status_code == 201, invite.text
        joined = person.post(
            "/invites/accept",
            {"token": app.state.mailer.token(person.user["email"]), "walletAddress": person.wallet},
        )
        assert joined.status_code == 200, joined.text
    return people, guild, lead.get(f"/projects/{project['id']}").json()


def manifest_for(project, people, now=1796000000):
    lead, second, third, client, resolver = people
    contributors = sorted([lead.wallet, second.wallet, third.wallet])
    return {
        "schemaVersion": "1",
        "chainId": "31337",
        "registry": project["registry"],
        "escrow": project["escrow"],
        "projectId": project["chainProjectId"],
        "version": "1",
        "prevHash": "0x" + "00" * 32,
        "client": client.wallet,
        "contributors": contributors,
        "resolver": resolver.wallet,
        "title": project["name"],
        "scope": "Synthetic café assistant — no customer data",
        "acceptanceCriteria": "Reviewed API",
        "signDeadline": str(now + 3600),
        "milestones": [
            {
                "milestoneId": "0x" + "01" * 32,
                "title": "Delivery",
                "scope": "API implementation",
                "acceptanceCriteria": "Tests pass",
                "token": project["token"],
                "budget": "180000000",
                "submissionDeadline": str(now + 86400),
                "reviewSeconds": "120",
                "challengeSeconds": "60",
                "resolutionSeconds": "180",
                "allocations": [
                    {"payee": wallet, "amount": amount, "fallbackPayeeBps": "5000"}
                    for wallet, amount in zip(
                        contributors, ["72000000", "63000000", "45000000"], strict=True
                    )
                ],
            }
        ],
    }
