from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import Actor
from app.auth.models import WalletLink
from app.core.errors import APIError, missing
from app.projects.models import Project, ProjectParty
from app.workspace.models import GuildMember


def guild_member(db: Session, guild_id: UUID, identity: Actor, admin: bool = False) -> GuildMember:
    member = db.get(GuildMember, (guild_id, identity.user.id))
    if member is None:
        raise missing()
    if admin and member.role != "admin":
        raise APIError(403, "FORBIDDEN", "A guild administrator is required.")
    return member


def project_access(
    db: Session, project_id: UUID, identity: Actor, lead: bool = False, lock: bool = False
) -> Project:
    query = select(Project).where(Project.id == project_id)
    project = db.scalar(query.with_for_update() if lock else query)
    if project is None:
        raise missing()
    party = db.get(ProjectParty, (project.id, identity.user.id))
    if project.lead_user_id != identity.user.id and party is None:
        # Guild administrators/members gain no implicit access to this private project.
        raise missing()
    if lead and project.lead_user_id != identity.user.id:
        raise APIError(403, "FORBIDDEN", "The project lead is required for this draft operation.")
    return project


def require_wallet(db: Session, user_id: UUID, chain_id: int, address: str) -> WalletLink:
    wallet = db.scalar(
        select(WalletLink).where(
            WalletLink.user_id == user_id,
            WalletLink.chain_id == chain_id,
            WalletLink.address == address,
            WalletLink.revoked_at.is_(None),
        )
    )
    if wallet is None:
        raise APIError(422, "WALLET_NOT_BOUND", "Use a currently verified wallet for this account.")
    return wallet
