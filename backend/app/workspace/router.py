import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.schemas import (
    GuildCreate,
    GuildRoleUpdate,
    GuildView,
    InviteAccept,
    InviteCreate,
    InviteView,
    MemberView,
    MessageResponse,
    Page,
)
from app.auth.crypto import sha256
from app.auth.dependencies import Actor, actor, mutation
from app.auth.models import User
from app.auth.router import user_view
from app.core.db import database
from app.core.errors import APIError, conflict, missing
from app.projects.access import guild_member, project_access, require_wallet
from app.projects.models import Project, ProjectParty
from app.projects.service import assign_client_namespace, ensure_mutable
from app.workspace.models import Guild, GuildMember, Invite

router = APIRouter(prefix="/api/v1", tags=["workspace"])


@router.post("/guilds", response_model=GuildView, status_code=201)
def create_guild(
    payload: GuildCreate, identity: Actor = Depends(mutation), db: Session = Depends(database)
):
    if not payload.name.strip():
        raise APIError(422, "INVALID_NAME", "A guild name is required.")
    guild = Guild(name=payload.name.strip(), created_by=identity.user.id)
    db.add(guild)
    db.flush()
    db.add(GuildMember(guild_id=guild.id, user_id=identity.user.id, role="admin"))
    return GuildView(id=guild.id, name=guild.name, role="admin")


@router.get("/guilds", response_model=Page[GuildView])
def list_guilds(
    cursor: UUID | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    query = (
        select(Guild, GuildMember).join(GuildMember).where(GuildMember.user_id == identity.user.id)
    )
    if cursor:
        query = query.where(Guild.id > cursor)
    rows = db.execute(query.order_by(Guild.id).limit(limit + 1)).all()
    return Page(
        items=[GuildView(id=g.id, name=g.name, role=m.role) for g, m in rows[:limit]],
        nextCursor=rows[limit - 1][0].id if len(rows) > limit else None,
    )


@router.get("/guilds/{guild_id}/members", response_model=Page[MemberView])
def list_members(
    guild_id: UUID,
    cursor: UUID | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    guild_member(db, guild_id, identity)
    query = select(User, GuildMember).join(GuildMember).where(GuildMember.guild_id == guild_id)
    if cursor:
        query = query.where(User.id > cursor)
    rows = db.execute(query.order_by(User.id).limit(limit + 1)).all()
    return Page(
        items=[MemberView(user=user_view(user), role=member.role) for user, member in rows[:limit]],
        nextCursor=rows[limit - 1][0].id if len(rows) > limit else None,
    )


@router.patch("/guilds/{guild_id}/members/{user_id}", response_model=MemberView)
def change_role(
    guild_id: UUID,
    user_id: UUID,
    payload: GuildRoleUpdate,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    guild_member(db, guild_id, identity, admin=True)
    db.scalar(select(Guild).where(Guild.id == guild_id).with_for_update())
    member = db.get(GuildMember, (guild_id, user_id))
    if member is None:
        raise missing()
    if member.role == "admin" and payload.role == "member":
        admins = db.scalar(
            select(func.count())
            .select_from(GuildMember)
            .where(GuildMember.guild_id == guild_id, GuildMember.role == "admin")
        )
        if admins <= 1:
            raise conflict("A guild must retain at least one administrator.")
    member.role = payload.role
    return MemberView(user=user_view(db.get(User, user_id)), role=member.role)


@router.post("/guilds/{guild_id}/invites", response_model=InviteView, status_code=201)
def create_invite(
    guild_id: UUID,
    payload: InviteCreate,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    if payload.projectId:
        project = project_access(db, payload.projectId, identity, lead=True, lock=True)
        if project.guild_id != guild_id:
            raise missing()
        if payload.role not in {"CLIENT", "CONTRIBUTOR", "RESOLVER"}:
            raise APIError(422, "INVALID_ROLE", "Use a project-party role for project invites.")
        ensure_mutable(db, project, request.app.state.registry)
    else:
        guild_member(db, guild_id, identity, admin=True)
        if payload.role not in {"admin", "member"}:
            raise APIError(422, "INVALID_ROLE", "Use a guild role for guild invites.")
    token = secrets.token_urlsafe(32)
    invite = Invite(
        guild_id=guild_id,
        project_id=payload.projectId,
        email=str(payload.email).casefold(),
        role=payload.role,
        token_hash=sha256(token),
        created_by=identity.user.id,
        expires_at=datetime.now(UTC) + timedelta(hours=24),
    )
    db.add(invite)
    db.flush()
    request.app.state.mailer.send(
        invite.email,
        "GuildFlow workspace invitation",
        f"You were invited to GuildFlow as {invite.role}.\n\n"
        f"One-use invitation code:\n\n{token}\n\n"
        "Sign in with this email, then use the invites/accept API. "
        "This does not sign an agreement or authorize payments.",
    )
    return InviteView(id=invite.id, expiresAt=invite.expires_at.isoformat())


@router.post("/invites/accept", response_model=MessageResponse)
def accept_invite(
    payload: InviteAccept,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    invite = db.scalar(
        select(Invite).where(Invite.token_hash == sha256(payload.token)).with_for_update()
    )
    now = datetime.now(UTC)
    if (
        not invite
        or invite.accepted_at
        or invite.expires_at <= now
        or invite.email != identity.user.email
    ):
        raise APIError(
            401, "INVALID_INVITE", "The invitation is invalid or unavailable to this account."
        )
    if invite.project_id:
        project = db.scalar(
            select(Project).where(Project.id == invite.project_id).with_for_update()
        )
        ensure_mutable(db, project, request.app.state.registry)
        if payload.walletAddress is None:
            raise APIError(422, "WALLET_REQUIRED", "A verified project wallet is required.")
        require_wallet(db, identity.user.id, project.chain_id, payload.walletAddress)
        if db.get(ProjectParty, (project.id, identity.user.id)):
            raise conflict("This account is already a project party.")
        existing = list(
            db.scalars(select(ProjectParty).where(ProjectParty.project_id == project.id))
        )
        if invite.role in {"CLIENT", "RESOLVER"} and any(p.role == invite.role for p in existing):
            raise conflict("That project role is already assigned.")
        if invite.role == "CONTRIBUTOR" and sum(p.role == "CONTRIBUTOR" for p in existing) >= 5:
            raise conflict("This project already has five contributors.")
        db.add(
            ProjectParty(
                project_id=project.id,
                user_id=identity.user.id,
                wallet_address=payload.walletAddress,
                role=invite.role,
            )
        )
        if invite.role == "CLIENT":
            assign_client_namespace(project, payload.walletAddress)
    else:
        db.scalar(select(Guild).where(Guild.id == invite.guild_id).with_for_update())
        if db.get(GuildMember, (invite.guild_id, identity.user.id)):
            raise conflict("This account is already a guild member.")
        db.add(GuildMember(guild_id=invite.guild_id, user_id=identity.user.id, role=invite.role))
    invite.accepted_at = now
    return MessageResponse(status="accepted")
