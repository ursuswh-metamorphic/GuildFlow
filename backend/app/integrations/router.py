import base64
import hashlib
import hmac
import json
import re
import secrets
from datetime import UTC, datetime, timedelta
from urllib.parse import urlencode
from uuid import UUID

from eth_hash.auto import keccak
from fastapi import APIRouter, Depends, Query, Request
from pydantic import Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.schemas import Input, MessageResponse, Page
from app.auth.crypto import sha256
from app.auth.dependencies import Actor, actor, mutation
from app.core.db import database
from app.core.errors import APIError, conflict, missing
from app.evidence.storage import decrypt, encrypt
from app.integrations.models import (
    GithubIdentity,
    GithubIntegration,
    GithubOAuthState,
    WebhookInbox,
)
from app.projects.access import project_access

router = APIRouter(prefix="/api/v1", tags=["GitHub integration"])


class GithubAuthorize(Input):
    installationId: int = Field(gt=0, lt=2**63)
    repositoryId: int = Field(gt=0, lt=2**63)


class AuthorizationView(Input):
    authorizationURL: str
    expiresAt: str


class InstallationView(Input):
    installationURL: str


class GithubConnectionView(Input):
    id: UUID
    installationId: int
    repositoryId: int
    fullName: str
    active: bool


def connection_view(row):
    return GithubConnectionView(
        id=row.id,
        installationId=row.installation_id,
        repositoryId=row.repository_id,
        fullName=row.full_name,
        active=row.active,
    )


def oauth_start(request, identity, db, project=None, target=None):
    s = request.app.state.settings
    if not s.github_client_id:
        raise APIError(503, "GITHUB_NOT_CONFIGURED", "Configure the GitHub App OAuth client first.")
    state = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(32)
    digest = sha256(state)
    expires = datetime.now(UTC) + timedelta(minutes=5)
    row = GithubOAuthState(
        user_id=identity.user.id,
        session_id=identity.session.id,
        project_id=project.id if project else None,
        installation_id=target.installationId if target else None,
        repository_id=target.repositoryId if target else None,
        state_hash=digest,
        pkce_ciphertext=encrypt(s, verifier.encode(), "oauth:" + digest),
        expires_at=expires,
    )
    db.add(row)
    challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    )
    url = "https://github.com/login/oauth/authorize?" + urlencode(
        {
            "client_id": s.github_client_id,
            "redirect_uri": s.github_callback_url,
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "allow_signup": "false",
        }
    )
    return AuthorizationView(authorizationURL=url, expiresAt=expires.isoformat())


@router.post("/integrations/github/identity", response_model=AuthorizationView)
def authorize_identity(
    request: Request, identity: Actor = Depends(mutation), db: Session = Depends(database)
):
    return oauth_start(request, identity, db)


@router.post(
    "/projects/{project_id}/integrations/github/authorize", response_model=AuthorizationView
)
def authorize_project(
    project_id: UUID,
    payload: GithubAuthorize,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lead=True, lock=True)
    return oauth_start(request, identity, db, project, payload)


@router.get("/projects/{project_id}/integrations/github/install", response_model=InstallationView)
def install_url(
    project_id: UUID,
    request: Request,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project_access(db, project_id, identity, lead=True)
    slug = request.app.state.settings.github_app_slug
    if not slug or not re.fullmatch(r"[A-Za-z0-9-]{1,100}", slug):
        raise APIError(503, "GITHUB_NOT_CONFIGURED", "Configure the authorized GitHub App slug.")
    return InstallationView(installationURL=f"https://github.com/apps/{slug}/installations/new")


@router.get("/integrations/github/callback", response_model=MessageResponse)
def callback(
    request: Request,
    code: str = Query(min_length=1, max_length=512),
    state: str = Query(pattern=r"^[A-Za-z0-9_-]{43}$"),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    # OAuth state + PKCE replace mutation CSRF on this exact session-bound callback.
    row = db.scalar(
        select(GithubOAuthState)
        .where(GithubOAuthState.state_hash == sha256(state))
        .with_for_update()
    )
    if (
        not row
        or row.used_at
        or row.expires_at <= datetime.now(UTC)
        or row.user_id != identity.user.id
        or row.session_id != identity.session.id
    ):
        raise APIError(
            401, "GITHUB_OAUTH_STATE_REJECTED", "The authorization state is invalid or expired."
        )
    project = (
        project_access(db, row.project_id, identity, lead=True, lock=True)
        if row.project_id
        else None
    )
    verifier = decrypt(
        request.app.state.settings, row.pkce_ciphertext, "oauth:" + row.state_hash
    ).decode()
    github = request.app.state.github
    token = github.exchange(code, verifier)
    user = github.user(token)
    current = db.get(GithubIdentity, identity.user.id)
    if current and current.account_id != user["id"]:
        raise conflict("GitHub account rotation is not supported for committed provenance.")
    if current is None:
        db.add(GithubIdentity(user_id=identity.user.id, account_id=user["id"], login=user["login"]))
    if project:
        repository = github.authorized_repository(token, row.installation_id, row.repository_id)
        integration = db.scalar(
            select(GithubIntegration)
            .where(
                GithubIntegration.project_id == project.id,
                GithubIntegration.repository_id == row.repository_id,
            )
            .with_for_update()
        )
        if integration is None:
            integration = GithubIntegration(
                project_id=project.id,
                installation_id=row.installation_id,
                repository_id=row.repository_id,
                full_name=repository["full_name"],
                authorized_by=identity.user.id,
            )
            db.add(integration)
        else:
            integration.active = True
            integration.installation_id = row.installation_id
            integration.full_name = repository["full_name"]
            integration.authorized_by = identity.user.id
    row.used_at = datetime.now(UTC)
    return MessageResponse(status="GitHub identity/repository authorization verified.")


@router.get("/projects/{project_id}/integrations/github", response_model=Page[GithubConnectionView])
def connections(
    project_id: UUID,
    cursor: UUID | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    query = select(GithubIntegration).where(GithubIntegration.project_id == project.id)
    if cursor:
        query = query.where(GithubIntegration.id > cursor)
    rows = list(db.scalars(query.order_by(GithubIntegration.id).limit(limit + 1)))
    return Page(
        items=[connection_view(row) for row in rows[:limit]],
        nextCursor=rows[limit - 1].id if len(rows) > limit else None,
    )


@router.delete(
    "/projects/{project_id}/integrations/github/{integration_id}", response_model=MessageResponse
)
def disconnect(
    project_id: UUID,
    integration_id: UUID,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lead=True, lock=True)
    integration = db.get(GithubIntegration, integration_id)
    if not integration or integration.project_id != project.id:
        raise missing()
    integration.active = False
    return MessageResponse(status="Disconnected; existing commitments are preserved.")


async def raw_webhook_body(request: Request):
    return await request.body()


@router.post("/webhooks/github", status_code=202, response_model=MessageResponse)
def webhook(
    request: Request, raw: bytes = Depends(raw_webhook_body), db: Session = Depends(database)
):
    secret = request.app.state.settings.github_webhook_secret
    if not secret or len(secret.get_secret_value()) < 32:
        raise APIError(503, "WEBHOOK_NOT_CONFIGURED", "The GitHub webhook secret is unavailable.")
    expected = (
        "sha256=" + hmac.new(secret.get_secret_value().encode(), raw, hashlib.sha256).hexdigest()
    )
    supplied = request.headers.get("x-hub-signature-256", "")
    if not re.fullmatch(r"sha256=[0-9a-f]{64}", supplied) or not hmac.compare_digest(
        expected, supplied
    ):
        raise APIError(401, "INVALID_WEBHOOK_SIGNATURE", "The webhook signature is invalid.")
    delivery = request.headers.get("x-github-delivery", "")
    event = request.headers.get("x-github-event", "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", delivery) or event not in {
        "pull_request",
        "ping",
        "installation",
        "installation_repositories",
    }:
        raise APIError(
            422, "UNSUPPORTED_WEBHOOK", "Use a supported GitHub delivery identifier/event."
        )
    try:
        body = json.loads(raw)
        if not isinstance(body, dict):
            raise ValueError("object")
    except ValueError:
        raise APIError(422, "INVALID_WEBHOOK", "The webhook body is invalid.") from None
    digest = "0x" + keccak(raw).hex()
    old = db.scalar(select(WebhookInbox).where(WebhookInbox.delivery_id == delivery))
    if old:
        if old.payload_hash != digest or old.event != event:
            raise conflict("Delivery ID was reused with a different payload.")
        return MessageResponse(status="Duplicate delivery already persisted.")
    db.add(
        WebhookInbox(
            delivery_id=delivery,
            event=event,
            payload_hash=digest,
            ciphertext=encrypt(request.app.state.settings, raw, "webhook:" + delivery),
        )
    )
    db.flush()
    return MessageResponse(
        status="Persisted for verified source readback; not yet source verified."
    )
