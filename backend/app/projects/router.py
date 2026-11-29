from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import delete, exists, select
from sqlalchemy.orm import Session

from app.api.schemas import Page, PartiesUpdate, ProjectCreate, ProjectView
from app.auth.dependencies import Actor, actor, mutation
from app.auth.models import User
from app.core.db import database
from app.core.errors import APIError, missing
from app.projects.access import guild_member, project_access, require_wallet
from app.projects.models import Project, ProjectParty
from app.projects.service import assign_client_namespace, ensure_mutable, project_view
from app.workspace.models import GuildMember, Invite

router = APIRouter(prefix="/api/v1", tags=["projects"])


@router.post("/guilds/{guild_id}/projects", response_model=ProjectView, status_code=201)
def create_project(
    guild_id: UUID,
    payload: ProjectCreate,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    guild_member(db, guild_id, identity)
    settings = request.app.state.settings
    if payload.chainId != settings.chain_id:
        raise APIError(422, "WRONG_CHAIN", "Use the configured project chain.")
    if not payload.name.strip():
        raise APIError(422, "INVALID_NAME", "A project name is required.")
    require_wallet(db, identity.user.id, payload.chainId, payload.leadWalletAddress)
    project = Project(
        guild_id=guild_id,
        name=payload.name.strip(),
        chain_id=payload.chainId,
        lead_user_id=identity.user.id,
        created_by=identity.user.id,
        registry_address=settings.registry_address,
        registry_code_hash=settings.registry_code_hash,
        escrow_address=settings.escrow_address,
        escrow_code_hash=settings.escrow_code_hash,
        evidence_address=settings.evidence_address,
        evidence_code_hash=settings.evidence_code_hash,
        token_address=settings.token_address,
    )
    db.add(project)
    db.flush()
    db.add(
        ProjectParty(
            project_id=project.id,
            user_id=identity.user.id,
            wallet_address=payload.leadWalletAddress,
            role="CONTRIBUTOR",
        )
    )
    db.flush()
    return project_view(db, project)


@router.get("/projects", response_model=Page[ProjectView])
def list_projects(
    request: Request,
    cursor: UUID | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    explicit = exists(
        select(ProjectParty.user_id).where(
            ProjectParty.project_id == Project.id, ProjectParty.user_id == identity.user.id
        )
    )
    query = select(Project).where((Project.lead_user_id == identity.user.id) | explicit)
    if cursor:
        query = query.where(Project.id > cursor)
    rows = list(db.scalars(query.order_by(Project.id).limit(limit + 1)).all())
    for project in rows[:limit]:
        if int(project.active_version):
            request.app.state.registry.verify_project_projection(db, project)
    return Page(
        items=[project_view(db, p) for p in rows[:limit]],
        nextCursor=rows[limit - 1].id if len(rows) > limit else None,
    )


@router.get("/projects/{project_id}", response_model=ProjectView)
def get_project(
    project_id: UUID,
    request: Request,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    if int(project.active_version):
        request.app.state.registry.verify_project_projection(db, project)
    return project_view(db, project)


@router.put("/projects/{project_id}/parties", response_model=ProjectView)
def replace_parties(
    project_id: UUID,
    payload: PartiesUpdate,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lead=True, lock=True)
    ensure_mutable(db, project, request.app.state.registry)
    inputs = payload.parties
    if len({p.userId for p in inputs}) != len(inputs) or len(
        {p.walletAddress for p in inputs}
    ) != len(inputs):
        raise APIError(422, "INVALID_PARTIES", "Each party needs a distinct account and wallet.")
    if (
        sum(p.role == "CLIENT" for p in inputs) != 1
        or sum(p.role == "RESOLVER" for p in inputs) != 1
        or not 2 <= sum(p.role == "CONTRIBUTOR" for p in inputs) <= 5
        or not any(p.userId == identity.user.id and p.role == "CONTRIBUTOR" for p in inputs)
    ):
        raise APIError(
            422,
            "INVALID_PARTIES",
            "Use one client, 2–5 contributors including lead, and one resolver.",
        )
    for party in inputs:
        user = db.get(User, party.userId)
        eligible = db.get(GuildMember, (project.guild_id, party.userId))
        invited = user and db.scalar(
            select(Invite.id)
            .where(
                Invite.project_id == project.id,
                Invite.email == user.email,
                Invite.accepted_at.is_not(None),
            )
            .limit(1)
        )
        if not user or (not eligible and not invited):
            raise missing()
        require_wallet(db, party.userId, project.chain_id, party.walletAddress)
    db.execute(delete(ProjectParty).where(ProjectParty.project_id == project.id))
    for party in inputs:
        db.add(
            ProjectParty(
                project_id=project.id,
                user_id=party.userId,
                wallet_address=party.walletAddress,
                role=party.role,
            )
        )
    client = next(p.walletAddress for p in inputs if p.role == "CLIENT")
    assign_client_namespace(project, client)
    db.flush()
    return project_view(db, project)
