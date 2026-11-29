import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agreements.manifest import project_identifier
from app.agreements.models import AgreementCandidate
from app.api.schemas import PartyInput, ProjectView
from app.core.errors import conflict
from app.projects.models import Project, ProjectParty


def parties(db: Session, project: Project) -> list[ProjectParty]:
    return list(
        db.scalars(
            select(ProjectParty)
            .where(ProjectParty.project_id == project.id)
            .order_by(ProjectParty.wallet_address)
        ).all()
    )


def ensure_mutable(db: Session, project: Project, registry) -> None:
    if (
        int(project.active_version) > 0
        or project.status != "DRAFT"
        or db.scalar(
            select(AgreementCandidate.id)
            .where(
                AgreementCandidate.project_id == project.id,
                AgreementCandidate.confirmed_tx.is_not(None),
            )
            .limit(1)
        )
    ):
        raise conflict("Activated project parties and wallets are immutable.")
    live = db.scalar(
        select(AgreementCandidate)
        .where(
            AgreementCandidate.project_id == project.id,
            AgreementCandidate.status.in_(["SIGNING", "SUBMITTED"]),
        )
        .limit(1)
    )
    snapshot = None
    if live:
        snapshot = registry.snapshot(project)
        if int(live.sign_deadline) <= snapshot["timestamp"] and snapshot["version"] == 0:
            live.status = "STALE"
            db.flush()
        else:
            raise conflict(
                "A live signing candidate locks draft parties until it expires or activates."
            )
    if project.registry_address and project.chain_project_id:
        if (snapshot or registry.snapshot(project))["version"] > 0:
            raise conflict(
                "This project is already active on-chain; reconcile it before continuing."
            )


def assign_client_namespace(project: Project, client: str) -> None:
    if not project.chain_project_id or project.chain_project_id[:42] != client:
        project.chain_project_id = project_identifier(client, secrets.token_bytes(12))


def project_view(db: Session, project: Project) -> ProjectView:
    return ProjectView(
        id=project.id,
        guildId=project.guild_id,
        name=project.name,
        chainId=project.chain_id,
        chainProjectId=project.chain_project_id,
        registry=project.registry_address,
        escrow=project.escrow_address,
        evidenceRegistry=project.evidence_address,
        token=project.token_address,
        status=project.status,
        leadUserId=project.lead_user_id,
        activeVersion=str(int(project.active_version)),
        parties=[
            PartyInput(userId=p.user_id, walletAddress=p.wallet_address, role=p.role)
            for p in parties(db, project)
        ],
    )
