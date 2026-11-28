import hmac
import secrets
from datetime import UTC, datetime, timedelta
from urllib.parse import urlsplit

from eth_keys.exceptions import BadSignature
from eth_utils import to_checksum_address
from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.api.schemas import (
    IdentityView,
    LoginRequest,
    LoginVerify,
    MessageResponse,
    UserView,
    WalletChallengeRequest,
    WalletChallengeView,
    WalletVerify,
    WalletView,
)
from app.auth.crypto import csrf_token, recover_personal, sha256
from app.auth.dependencies import COOKIE, Actor, actor, mutation, require_origin
from app.auth.models import LoginSession, LoginToken, User, WalletChallenge, WalletLink
from app.auth.rate_limits import client_ip, consume
from app.core.db import database
from app.core.errors import APIError, conflict, missing

router = APIRouter(prefix="/api/v1", tags=["authentication"])


def user_view(user: User) -> UserView:
    return UserView(id=user.id, email=user.email, displayName=user.display_name)


def wallet_view(wallet: WalletLink) -> WalletView:
    return WalletView(id=wallet.id, chainId=wallet.chain_id, address=wallet.address)


def identity_view(request: Request, db: Session, identity: Actor) -> IdentityView:
    wallets = db.scalars(
        select(WalletLink).where(
            WalletLink.user_id == identity.user.id, WalletLink.revoked_at.is_(None)
        )
    ).all()
    return IdentityView(
        user=user_view(identity.user),
        wallets=[wallet_view(w) for w in wallets],
        csrfToken=csrf_token(identity.raw_token, request.app.state.settings.allowed_origin),
    )


@router.post("/auth/login-request", status_code=202, response_model=MessageResponse)
def login_request(payload: LoginRequest, request: Request, db: Session = Depends(database)):
    require_origin(request)
    email = str(payload.email).casefold()
    consume(request, "login-request-ip", client_ip(request), 20)
    consume(request, "login-request-email", email, 5)
    token = secrets.token_urlsafe(32)
    db.add(
        LoginToken(
            email=email,
            token_hash=sha256(token),
            expires_at=(
                datetime.now(UTC) + timedelta(seconds=request.app.state.settings.login_seconds)
            ),
        )
    )
    db.flush()
    request.app.state.mailer.send(
        email,
        "GuildFlow sign-in code",
        f"Your one-use GuildFlow sign-in code:\n\n{token}\n\n"
        "Use it with the login-verify API. It expires in 10 minutes. "
        "Do not share this code. GuildFlow never asks for a private key.",
    )
    return MessageResponse(status="If delivery is available, a sign-in code has been sent.")


@router.post("/auth/login-verify", response_model=IdentityView)
def login_verify(
    payload: LoginVerify, request: Request, response: Response, db: Session = Depends(database)
):
    require_origin(request)
    consume(request, "login-verify-ip", client_ip(request), 30)
    token = db.scalar(
        select(LoginToken).where(LoginToken.token_hash == sha256(payload.token)).with_for_update()
    )
    now = datetime.now(UTC)
    if not token or token.used_at or token.expires_at <= now:
        raise APIError(401, "INVALID_LOGIN", "The sign-in code is invalid or expired.")
    token.used_at = now
    user_id = db.execute(
        insert(User)
        .values(
            email=token.email,
            display_name=token.email.split("@")[0],
        )
        .on_conflict_do_nothing(index_elements=["email"])
        .returning(User.id)
    ).scalar_one_or_none()
    user = (
        db.get(User, user_id)
        if user_id
        else db.scalar(select(User).where(User.email == token.email))
    )
    # A new random session always replaces an existing browser cookie, preventing fixation.
    raw = secrets.token_urlsafe(32)
    session = LoginSession(
        user_id=user.id,
        token_hash=sha256(raw),
        expires_at=now + timedelta(seconds=request.app.state.settings.session_seconds),
    )
    db.add(session)
    db.flush()
    response.set_cookie(
        COOKIE,
        raw,
        max_age=request.app.state.settings.session_seconds,
        httponly=True,
        secure=not request.app.state.settings.allow_insecure_cookies,
        samesite="lax",
        path="/",
    )
    return identity_view(request, db, Actor(user, session, raw))


@router.get("/me", response_model=IdentityView)
def me(request: Request, identity: Actor = Depends(actor), db: Session = Depends(database)):
    return identity_view(request, db, identity)


@router.post("/auth/logout", response_model=MessageResponse)
def logout(request: Request, response: Response, identity: Actor = Depends(mutation)):
    identity.session.revoked_at = datetime.now(UTC)
    response.delete_cookie(
        COOKIE,
        path="/",
        httponly=True,
        secure=not request.app.state.settings.allow_insecure_cookies,
        samesite="lax",
    )
    return MessageResponse(status="signed_out")


@router.post("/wallets/challenge", response_model=WalletChallengeView)
def wallet_challenge(
    payload: WalletChallengeRequest,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    settings = request.app.state.settings
    if payload.chainId != settings.chain_id:
        raise APIError(422, "WRONG_CHAIN", "Use the configured project chain.")
    now = datetime.now(UTC)
    expires = now + timedelta(seconds=settings.wallet_challenge_seconds)
    nonce = secrets.token_hex(16)
    message = (
        f"{urlsplit(settings.allowed_origin).netloc} wants you to sign in "
        "with your Ethereum account:\n"
        f"{to_checksum_address(payload.address)}\n\n"
        "Bind this wallet to your verified GuildFlow account. This does not authorize payments.\n\n"
        f"URI: {settings.allowed_origin}\nVersion: 1\nChain ID: {payload.chainId}\nNonce: {nonce}\n"
        f"Issued At: {now.isoformat().replace('+00:00', 'Z')}\n"
        f"Expiration Time: {expires.isoformat().replace('+00:00', 'Z')}\n"
        f"Request ID: {identity.session.id}"
    )
    challenge = WalletChallenge(
        user_id=identity.user.id,
        session_id=identity.session.id,
        chain_id=payload.chainId,
        address=payload.address,
        origin=settings.allowed_origin,
        nonce_hash=sha256(nonce),
        message_hash=sha256(message),
        expires_at=expires,
    )
    db.add(challenge)
    db.flush()
    return WalletChallengeView(id=challenge.id, message=message, expiresAt=expires.isoformat())


@router.post("/wallets/verify", response_model=WalletView)
def wallet_verify(
    payload: WalletVerify,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    challenge = db.scalar(
        select(WalletChallenge)
        .where(
            WalletChallenge.id == payload.challengeId,
            WalletChallenge.user_id == identity.user.id,
            WalletChallenge.session_id == identity.session.id,
        )
        .with_for_update()
    )
    settings = request.app.state.settings
    now = datetime.now(UTC)
    if (
        not challenge
        or challenge.used_at
        or challenge.expires_at <= now
        or challenge.origin != settings.allowed_origin
        or challenge.chain_id != settings.chain_id
        or not hmac.compare_digest(challenge.message_hash, sha256(payload.message))
    ):
        raise APIError(401, "INVALID_CHALLENGE", "The wallet challenge is invalid or expired.")
    try:
        recovered = recover_personal(payload.message, payload.signature)
    except (ValueError, TypeError, BadSignature):
        raise APIError(401, "INVALID_SIGNATURE", "The wallet signature is invalid.") from None
    if recovered != challenge.address:
        raise APIError(401, "INVALID_SIGNATURE", "The wallet signature is invalid.")
    request.app.state.registry.require_eoa(challenge.address)
    existing = db.scalar(
        select(WalletLink)
        .where(
            WalletLink.chain_id == challenge.chain_id,
            WalletLink.address == challenge.address,
            WalletLink.revoked_at.is_(None),
        )
        .with_for_update()
    )
    if existing and existing.user_id != identity.user.id:
        raise conflict("That wallet is already bound to another account.")
    challenge.used_at = now
    if existing:
        return wallet_view(existing)
    wallet = WalletLink(
        user_id=identity.user.id,
        chain_id=challenge.chain_id,
        address=challenge.address,
        verified_at=now,
    )
    db.add(wallet)
    db.flush()
    return wallet_view(wallet)


@router.delete("/wallets/{wallet_id}", response_model=MessageResponse)
def revoke_wallet(
    wallet_id: str, identity: Actor = Depends(mutation), db: Session = Depends(database)
):
    from uuid import UUID

    try:
        identifier = UUID(wallet_id)
    except ValueError:
        raise missing() from None
    wallet = db.scalar(
        select(WalletLink)
        .where(WalletLink.id == identifier, WalletLink.user_id == identity.user.id)
        .with_for_update()
    )
    if wallet is None:
        raise missing()
    if wallet.revoked_at is None:
        wallet.revoked_at = datetime.now(UTC)
    return MessageResponse(status="revoked; signed project wallets remain unchanged")
