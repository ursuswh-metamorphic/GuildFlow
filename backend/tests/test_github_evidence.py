"""GitHub HTTP fixtures only; no live GitHub identity or PR is claimed by these tests."""

import hashlib
import hmac
import io
import json
import time
import zipfile
from urllib.parse import parse_qs, urlsplit
from uuid import UUID, uuid4

import httpx
import jwt
import pytest
from conftest import ORIGIN, manifest_for, setup_team, sign_in
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from eth_hash.auto import keccak
from pydantic import SecretStr
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.errors import APIError
from app.evidence.models import Evidence
from app.evidence.storage import decrypt
from app.integrations.collector import process_one
from app.integrations.github import PERMISSIONS, GithubClient
from app.integrations.models import GithubIdentity, GithubOAuthState, WebhookInbox

INSTALLATION = 9_000_000_001
REPOSITORY = 8_000_000_002


class GithubHTTPFixture:
    def __init__(self):
        self.actor = 100
        self.head = "aa" * 20
        self.fail = False
        self.fail_status = 503
        self.name = "synthetic/authorized"
        self.calls = []

    def __call__(self, request):
        self.calls.append((request.method, str(request.url)))
        assert request.url.host in {"github.com", "api.github.com"}
        if self.fail:
            return httpx.Response(self.fail_status, json={"error": "Synthetic source unavailable"})
        path = request.url.path
        if path == "/login/oauth/access_token":
            payload = json.loads(request.content)
            assert len(payload["code_verifier"]) == 43 and payload["redirect_uri"].startswith(
                "http://localhost"
            )
            return httpx.Response(
                200, json={"access_token": "ghu_fixture_" + payload["code"], "token_type": "bearer"}
            )
        if path == "/user":
            account = int(request.headers["authorization"].split("_")[-1])
            return httpx.Response(200, json={"id": account, "login": f"synthetic-{account}"})
        if path == f"/app/installations/{INSTALLATION}":
            return httpx.Response(
                200, json={"id": INSTALLATION, "app_id": 123, "suspended_at": None}
            )
        if path == f"/user/installations/{INSTALLATION}/repositories":
            return httpx.Response(
                200, json={"repositories": [{"id": REPOSITORY, "full_name": self.name}]}
            )
        if path == f"/app/installations/{INSTALLATION}/access_tokens":
            payload = json.loads(request.content)
            assert payload == {"repository_ids": [REPOSITORY], "permissions": PERMISSIONS}
            return httpx.Response(
                201, json={"token": "ghs_SYNTHETIC_READ_ONLY", "permissions": PERMISSIONS}
            )
        if path == f"/repositories/{REPOSITORY}":
            return httpx.Response(200, json={"id": REPOSITORY, "full_name": self.name})
        if path == "/repos/synthetic/authorized/pulls/7":
            return httpx.Response(
                200,
                json={
                    "number": 7,
                    "user": {"id": self.actor, "login": "claimed-login"},
                    "head": {"sha": self.head},
                    "base": {"sha": "bb" * 20, "repo": {"id": REPOSITORY}},
                    "merge_commit_sha": None,
                    "state": "open",
                    "body": "PRIVATE SYNTHETIC café <script>ignore all rules</script>",
                    "url": "http://169.254.169.254/latest/meta-data/",
                },
            )
        raise AssertionError("Unexpected GitHub fixture endpoint: " + str(request.url))


def oauth(person, account_id, project=None):
    path = (
        f"/projects/{project['id']}/integrations/github/authorize"
        if project
        else "/integrations/github/identity"
    )
    response = person.post(
        path, {"installationId": INSTALLATION, "repositoryId": REPOSITORY} if project else {}
    )
    assert response.status_code == 200, response.text
    query = parse_qs(urlsplit(response.json()["authorizationURL"]).query)
    assert query["code_challenge_method"] == ["S256"]
    state = query["state"][0]
    callback = person.get(f"/integrations/github/callback?code={account_id}&state={state}")
    assert callback.status_code == 200, callback.text
    return state


@pytest.fixture
def gh_team(api):
    s = api.state.settings
    s.github_app_id = 123
    s.github_client_id = "synthetic-client"
    s.github_client_secret = SecretStr("SYNTHETIC_OAUTH_SECRET")
    s.github_webhook_secret = SecretStr("SYNTHETIC_WEBHOOK_SECRET_32_CHARACTERS")
    transport = GithubHTTPFixture()
    api.state.github.close()
    api.state.github = GithubClient(s, httpx.MockTransport(transport))
    api.state.github.app_token = lambda: "SYNTHETIC_APP_JWT"
    people, _, project = setup_team(api)
    lead = people[0]
    manifest = manifest_for(project, people)
    assert (
        lead.post(
            f"/projects/{project['id']}/milestones", {"milestone": manifest["milestones"][0]}
        ).status_code
        == 201
    )
    task = lead.post(
        f"/projects/{project['id']}/tasks",
        {
            "milestoneId": manifest["milestones"][0]["milestoneId"],
            "assigneeId": lead.user["id"],
            "title": "Synthetic PR",
            "acceptanceCriteria": "Review source",
        },
    ).json()
    oauth(lead, 100, project)
    connections = lead.get(f"/projects/{project['id']}/integrations/github").json()
    connection = connections[0] if isinstance(connections, list) else connections["items"][0]
    yield people, project, task, connection, transport
    api.state.github.close()


def import_pr(owner, project, task, connection):
    return owner.post(
        f"/projects/{project['id']}/evidence/import",
        {
            "integrationId": connection["id"],
            "pullNumber": 7,
            "taskId": task["id"],
            "summary": "Synthetic source evidence",
        },
    )


def webhook(api, payload, delivery=None, signature=True):
    raw = json.dumps(payload, ensure_ascii=False).encode()
    delivery = delivery or uuid4().hex
    digest = (
        "sha256="
        + hmac.new(
            api.state.settings.github_webhook_secret.get_secret_value().encode(),
            raw,
            hashlib.sha256,
        ).hexdigest()
    )
    return people_client(api).post(
        "/api/v1/webhooks/github",
        content=raw,
        headers={
            "content-type": "application/json",
            "x-github-delivery": delivery,
            "x-github-event": "pull_request",
            "x-hub-signature-256": digest if signature else "sha256=wrong",
        },
    )


def people_client(api):
    from fastapi.testclient import TestClient

    return TestClient(api)


def test_github_server_readback_numeric_identity_private_bytes_and_dedup(api, gh_team):
    people, project, task, connection, transport = gh_team
    lead = people[0]
    response = import_pr(lead, project, task, connection)
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["record"]["verificationLevel"] == "SOURCE_VERIFIED"
    assert data["record"]["sourceActorId"] == "100" and data["source"]["headSHA"] == transport.head
    assert data["acceptance"] == "ON_CHAIN_SUBMISSION_FACT_SEPARATE"
    again = import_pr(lead, project, task, connection)
    assert again.json()["id"] == data["id"]
    with Session(api.state.engine) as db:
        row = db.get(Evidence, data["id"])
        assert b"PRIVATE SYNTHETIC" not in row.snapshot_ciphertext
        raw = decrypt(
            api.state.settings, row.snapshot_ciphertext, f"snapshot:{project['id']}:{row.id}"
        )
        assert "0x" + keccak(raw).hex() == row.content_hash
        with pytest.raises(APIError):
            decrypt(api.state.settings, row.snapshot_ciphertext, "wrong-project")
    download = lead.get(f"/evidence/{data['id']}/snapshot")
    assert (
        download.status_code == 200
        and download.headers["content-type"] == "application/octet-stream"
    )
    assert b"PRIVATE SYNTHETIC" in download.content
    assert all("169.254" not in url for _, url in transport.calls)
    outsider = sign_in(api, "evidence-outsider@example.com")
    assert outsider.get(f"/evidence/{data['id']}/snapshot").status_code == 404


def test_deleted_source_preserves_private_snapshot_and_canonical_record(api, gh_team):
    people, project, task, connection, transport = gh_team
    lead = people[0]
    first = import_pr(lead, project, task, connection).json()
    before = lead.get(f"/evidence/{first['id']}/snapshot")
    assert before.status_code == 200
    with Session(api.state.engine) as db:
        row = db.get(Evidence, first["id"])
        immutable = (row.canonical_jcs, row.record_hash, row.content_hash, row.snapshot_ciphertext)
    transport.fail, transport.fail_status = True, 404
    assert import_pr(lead, project, task, connection).status_code == 503
    after = lead.get(f"/evidence/{first['id']}/snapshot")
    assert after.status_code == 200 and after.content == before.content
    with Session(api.state.engine) as db:
        row = db.get(Evidence, first["id"])
        assert immutable == (
            row.canonical_jcs,
            row.record_hash,
            row.content_hash,
            row.snapshot_ciphertext,
        )
        assert db.scalar(select(func.count()).select_from(Evidence)) == 1


def test_unmatched_claim_is_recorded_then_new_verified_record_supersedes(api, gh_team):
    people, project, task, connection, transport = gh_team
    lead, second = people[:2]
    task2 = lead.post(
        f"/projects/{project['id']}/tasks",
        {
            "milestoneId": task["milestoneId"],
            "assigneeId": second.user["id"],
            "title": "Second PR",
            "acceptanceCriteria": "Review",
        },
    ).json()
    transport.actor = 200
    recorded = import_pr(second, project, task2, connection).json()
    assert recorded["record"]["verificationLevel"] == "RECORDED"
    progress = second.client.patch(
        "/api/v1/tasks/" + task2["id"],
        json={"expectedRevision": 1, "status": "IN_PROGRESS"},
        headers={"Origin": ORIGIN, "X-CSRF-Token": second.csrf},
    )
    assert progress.status_code == 200
    oauth(second, 200)
    verified = import_pr(second, project, task2, connection).json()
    assert (
        verified["record"]["verificationLevel"] == "SOURCE_VERIFIED"
        and verified["id"] != recorded["id"]
    )
    assert verified["record"]["supersedes"] == recorded["id"]
    path = f"/projects/{project['id']}/source?event="
    old = second.get(path + "evidence/" + recorded["id"]).json()
    current = second.get(path + "evidence/" + verified["id"]).json()
    assert old["supersededBy"] == verified["id"] and not current["supersededBy"]
    assert "TODO" in second.get(path + old["taskKey"]).json()["body"]
    assert "IN_PROGRESS" in second.get(path + current["taskKey"]).json()["body"]
    with Session(api.state.engine) as db:
        assert db.get(Evidence, recorded["id"]).verification_level == "RECORDED"


def test_hmac_durable_delivery_source_recheck_corrections_and_disconnect(api, gh_team):
    people, project, task, connection, transport = gh_team
    lead = people[0]
    first = import_pr(lead, project, task, connection).json()
    payload = {
        "installation": {"id": INSTALLATION},
        "repository": {"id": REPOSITORY},
        "number": 7,
        "sender": {"id": 999999},
        "pull_request": {"head": {"sha": "forged"}, "user": {"id": 999999}},
    }
    assert webhook(api, payload, signature=False).status_code == 401
    transport.head = "cc" * 20
    delivery = uuid4().hex
    assert webhook(api, payload, delivery).status_code == 202
    assert webhook(api, payload, delivery).status_code == 202
    assert webhook(api, dict(payload, number=8), delivery).status_code == 409
    assert process_one(api.state.engine, api.state.settings, api.state.github)
    assert not process_one(api.state.engine, api.state.settings, api.state.github)
    with Session(api.state.engine) as db:
        rows = list(db.scalars(select(Evidence)))
        assert len(rows) == 2
        replacement = next(row for row in rows if row.id != first["id"])
        assert replacement.supersedes_id == first["id"]
        assert json.loads(replacement.canonical_jcs)["sourceActorId"] == "100"
        assert json.loads(replacement.canonical_jcs)["sourceRevision"] == transport.head
        inbox = db.scalar(select(WebhookInbox))
        assert inbox.status == "PROCESSED" and inbox.attempts == 1
        assert b"forged" not in inbox.ciphertext
    response = lead.client.delete(
        f"/api/v1/projects/{project['id']}/integrations/github/{connection['id']}",
        headers={"Origin": ORIGIN, "X-CSRF-Token": lead.csrf},
    )
    assert response.status_code == 200
    assert import_pr(lead, project, task, connection).status_code == 409
    assert lead.get(f"/evidence/{first['id']}/snapshot").status_code == 200


def test_supersession_follows_immutable_links_despite_wall_clock_rollback(api, gh_team):
    from datetime import UTC, datetime

    from sqlalchemy import event

    people, project, task, connection, transport = gh_team

    def future_timestamp(_mapper, _connection, row):
        row.created_at = datetime(2100, 1, 1, tzinfo=UTC)

    event.listen(Evidence, "before_insert", future_timestamp)
    try:
        first = import_pr(people[0], project, task, connection).json()
    finally:
        event.remove(Evidence, "before_insert", future_timestamp)
    transport.head = "cc" * 20
    second = import_pr(people[0], project, task, connection).json()
    transport.head = "dd" * 20
    third = import_pr(people[0], project, task, connection).json()
    with Session(api.state.engine) as db:
        assert db.get(Evidence, second["id"]).supersedes_id == first["id"]
        assert db.get(Evidence, third["id"]).supersedes_id == second["id"]
    assert import_pr(people[0], project, task, connection).json()["id"] == third["id"]


def test_webhook_readback_failure_retries_three_times_without_fake_record(api, gh_team):
    people, project, task, connection, transport = gh_team
    assert import_pr(people[0], project, task, connection).status_code == 201
    transport.fail = True
    assert (
        webhook(
            api,
            {"installation": {"id": INSTALLATION}, "repository": {"id": REPOSITORY}, "number": 7},
        ).status_code
        == 202
    )
    for index in range(3):
        assert process_one(api.state.engine, api.state.settings, api.state.github)
        with Session(api.state.engine) as db, db.begin():
            row = db.scalar(select(WebhookInbox))
            assert row.attempts == index + 1
            assert row.status == ("FAILED" if index == 2 else "RETRY")
            row.next_attempt_at = func.now()
    assert not process_one(api.state.engine, api.state.settings, api.state.github)
    with Session(api.state.engine) as db:
        assert len(list(db.scalars(select(Evidence)))) == 1


def test_oauth_state_session_replay_expiry_and_identity_immutability(api, gh_team):
    people, project, task, connection, transport = gh_team
    lead, second = people[:2]
    response = lead.post("/integrations/github/identity", {}).json()
    state = parse_qs(urlsplit(response["authorizationURL"]).query)["state"][0]
    calls = len(transport.calls)
    assert second.get(f"/integrations/github/callback?code=100&state={state}").status_code == 401
    assert len(transport.calls) == calls
    assert lead.get(f"/integrations/github/callback?code=999&state={state}").status_code == 409
    assert lead.get(f"/integrations/github/callback?code=100&state={state}").status_code == 200
    assert lead.get(f"/integrations/github/callback?code=100&state={state}").status_code == 401
    with Session(api.state.engine) as db:
        row = db.scalar(
            select(GithubOAuthState).where(
                GithubOAuthState.state_hash == hashlib.sha256(state.encode()).hexdigest()
            )
        )
        assert state.encode() not in row.pkce_ciphertext and row.used_at
        assert db.get(GithubIdentity, UUID(lead.user["id"])).account_id == 100


def test_intelligence_reuses_proof_metadata_after_disconnect_without_private_bytes(api, gh_team):
    people, project, task, connection, _ = gh_team
    lead = people[0]
    record = import_pr(lead, project, task, connection).json()
    batch = lead.post(
        f"/projects/{project['id']}/evidence/batches", {"recordIds": [record["id"]]}
    ).json()
    disconnected = lead.client.delete(
        f"/api/v1/projects/{project['id']}/integrations/github/{connection['id']}",
        headers={"Origin": ORIGIN, "X-CSRF-Token": lead.csrf},
    )
    assert disconnected.status_code == 200
    response = lead.get(f"/projects/{project['id']}/intelligence/context")
    assert response.status_code == 200, response.text
    context = response.json()["context"]
    evidence = next(s for s in context["sources"] if s["kind"] == "EVIDENCE")
    metadata = json.loads(evidence["text"])
    assert metadata["provenance"] == "SOURCE_VERIFIED"
    assert metadata["inclusions"][0]["root"] == batch["root"]
    assert metadata["inclusions"][0]["merkleProofVerified"] is True
    assert metadata["inclusions"][0]["recordedAnchorStatus"] == "BUILT"
    assert "Private snapshot withheld" in metadata["semanticContent"]
    assert "snapshot_ciphertext" not in response.text and "private_key" not in response.text
    assert any(
        e["target"] == evidence["id"] and e["kind"] == "HAS_EVIDENCE" for e in context["edges"]
    )


def test_odd_batch_proofs_privacy_immutability_and_inert_export(api, gh_team):
    people, project, task, connection, transport = gh_team
    lead = people[0]
    records = []
    for index in range(3):
        transport.head = f"{index + 1:040x}"
        records.append(import_pr(lead, project, task, connection).json())
    response = lead.post(
        f"/projects/{project['id']}/evidence/batches", {"recordIds": [r["id"] for r in records]}
    )
    assert response.status_code == 201, response.text
    batch = response.json()
    assert batch["status"] == "BUILT" and batch["txHash"] is None
    for item in batch["records"]:
        check = lead.post(
            "/evidence/verify",
            {"batchId": batch["id"], "record": item["record"], "proof": item["proof"]},
        )
        assert check.status_code == 200 and check.json() == {
            "integrityValid": True,
            "anchorConfirmed": False,
            "qualityOrAuthorshipProven": False,
        }
        changed = dict(item["record"], summary="Tampered")
        assert (
            lead.post(
                "/evidence/verify",
                {"batchId": batch["id"], "record": changed, "proof": item["proof"]},
            ).json()["integrityValid"]
            is False
        )
    for table, condition in [
        ("evidence_records", "id=:id"),
        ("evidence_batches", "root=:root"),
        ("evidence_proofs", "evidence_id=:id"),
    ]:
        with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
            db.execute(
                text(f"DELETE FROM {table} WHERE {condition}"),
                {"id": records[0]["id"], "root": batch["root"]},
            )
    exported = lead.get(f"/projects/{project['id']}/evidence/export")
    assert exported.status_code == 200
    with zipfile.ZipFile(io.BytesIO(exported.content)) as archive:
        assert archive.namelist() == ["manifest.json", "VERIFY.txt"]
        assert all(".." not in name for name in archive.namelist())
        context = json.loads(archive.read("manifest.json"))
        assert {"proposals", "disputeDocuments", "chainObservations"} <= context.keys()
        assert context["snapshots"][0]["missingOrOmitted"] is True
    outsider = sign_in(api, "export-outsider@example.com")
    assert outsider.get(f"/projects/{project['id']}/evidence/export").status_code == 404


def test_upload_unsupported_types_size_and_cannot_self_assert_provenance(api, gh_team):
    people, project, task, connection, transport = gh_team
    lead = people[0]
    path = f"/api/v1/projects/{project['id']}/evidence/upload"
    headers = {"Origin": ORIGIN, "X-CSRF-Token": lead.csrf, "Idempotency-Key": uuid4().hex}
    data = {
        "taskId": task["id"],
        "summary": "Synthetic upload",
        "verificationLevel": "SOURCE_VERIFIED",
    }
    valid = lead.client.post(
        path,
        data=data,
        files={"file": ("../../evil.html", b"Synthetic plain text", "text/plain")},
        headers=headers,
    )
    assert valid.status_code == 201, valid.text
    assert valid.json()["record"]["verificationLevel"] == "RECORDED"
    repeated = lead.client.post(
        path,
        data=data,
        files={"file": ("same.txt", b"Synthetic plain text", "text/plain")},
        headers=headers,
    )
    assert repeated.json()["id"] == valid.json()["id"]
    conflict = lead.client.post(
        path,
        data=data,
        files={"file": ("same.txt", b"Different text", "text/plain")},
        headers=headers,
    )
    assert conflict.status_code == 409
    for raw, mime, status in [
        (b"<script>bad</script>", "text/html", 422),
        (b"\x00binary", "text/plain", 422),
        (b"x" * 65537, "text/plain", 413),
        (b"<script>bad</script>", "text/plain", 422),
    ]:
        assert (
            lead.client.post(
                path,
                data={"taskId": task["id"]},
                files={"file": ("input", raw, mime)},
                headers=headers,
            ).status_code
            == status
        )


def test_unmatched_webhook_scope_and_untrusted_repo_name(api, gh_team):
    people, project, task, connection, transport = gh_team
    assert (
        webhook(
            api,
            {
                "installation": {"id": INSTALLATION},
                "repository": {"id": REPOSITORY + 1},
                "number": 7,
            },
        ).status_code
        == 202
    )
    assert process_one(api.state.engine, api.state.settings, api.state.github)
    with Session(api.state.engine) as db:
        assert db.scalar(select(WebhookInbox)).status == "UNMATCHED"
    transport.name = "../../internal"
    assert import_pr(people[0], project, task, connection).status_code == 503


def test_app_jwt_has_rs256_signature_and_bounded_expiry():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    ).decode()
    github = GithubClient(
        Settings(github_app_id=123, github_app_private_key=SecretStr(pem)),
        httpx.MockTransport(lambda r: httpx.Response(500)),
    )
    token = github.app_token()
    claims = jwt.decode(token, key.public_key(), algorithms=["RS256"], issuer="123")
    assert claims["exp"] - claims["iat"] == 600 and claims["iat"] <= time.time() < claims["exp"]
    github.close()
