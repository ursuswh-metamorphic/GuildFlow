import hmac
from dataclasses import dataclass, field
from datetime import UTC, datetime

from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.crypto import csrf_token, sha256
from app.auth.models import LoginSession, User
from app.auth.rate_limits import consume
from app.core.db import database
from app.core.errors import APIError

COOKIE = "guildflow_session"


@dataclass
class Actor:
    user: User
    session: LoginSession
    raw_token: str = field(repr=False)


def require_origin(request: Request) -> None:
    if request.headers.get("origin") != request.app.state.settings.allowed_origin:
        raise APIError(403, "ORIGIN_REJECTED", "Use the configured GuildFlow application origin.")


def actor(request: Request, db: Session = Depends(database)) -> Actor:
    token = request.cookies.get(COOKIE, "")
    if len(token) != 43:
        raise APIError(401, "UNAUTHENTICATED", "Sign in to continue.")
    session = db.scalar(select(LoginSession).where(LoginSession.token_hash == sha256(token)))
    if not session or session.revoked_at or session.expires_at <= datetime.now(UTC):
        raise APIError(401, "UNAUTHENTICATED", "Sign in to continue.")
    user = db.get(User, session.user_id)
    if user is None:
        raise APIError(401, "UNAUTHENTICATED", "Sign in to continue.")
    return Actor(user, session, token)


def mutation(request: Request, identity: Actor = Depends(actor)) -> Actor:
    require_origin(request)
    expected = csrf_token(identity.raw_token, request.app.state.settings.allowed_origin)
    if not hmac.compare_digest(expected, request.headers.get("x-csrf-token", "")):
        raise APIError(403, "CSRF_REJECTED", "Refresh the session CSRF token before retrying.")
    consume(request, "mutation", str(identity.user.id), 120, 60)
    return identity
