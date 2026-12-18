import json
from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.agreements.models import AgreementCandidate, AgreementTerm
from app.api.schemas import Page
from app.auth.dependencies import Actor, actor, mutation
from app.core.db import database
from app.core.errors import APIError, conflict, missing
from app.projects.access import project_access
from app.projects.models import ProjectParty
from app.work_items.models import MilestoneDraft, Proposal, Task, Vote
from app.work_items.schemas import (
    MilestoneCreate,
    MilestoneView,
    ProposalCreate,
    ProposalView,
    TaskCreate,
    TaskUpdate,
    TaskView,
    VoteInput,
    VoteView,
)

router = APIRouter(prefix="/api/v1", tags=["tasks and governance"])


def contributor(db, project, user_id):
    party = db.get(ProjectParty, (project.id, user_id))
    if party is None or party.role != "CONTRIBUTOR":
        raise APIError(422, "CONTRIBUTOR_REQUIRED", "Assign a fixed project contributor.")
    return party


def active_manifest(db, project, version=None):
    version = int(project.active_version) if version is None else version
    row = db.scalar(
        select(AgreementCandidate).where(
            AgreementCandidate.project_id == project.id,
            AgreementCandidate.version == version,
            AgreementCandidate.status.in_(["ACTIVE", "SUPERSEDED"]),
        )
    )
    return json.loads(row.manifest_jcs) if row else None


def known_milestone(db, project, milestone_id):
    draft = db.scalar(
        select(MilestoneDraft)
        .where(MilestoneDraft.project_id == project.id, MilestoneDraft.milestone_id == milestone_id)
        .order_by(MilestoneDraft.revision.desc())
        .limit(1)
    )
    current = active_manifest(db, project)
    if not draft and not (
        current and any(m["milestoneId"] == milestone_id for m in current["milestones"])
    ):
        raise missing()


def signed_milestone(db, project, milestone_id):
    return (
        db.scalar(
            select(AgreementTerm.agreement_id)
            .join(AgreementCandidate)
            .where(
                AgreementCandidate.project_id == project.id,
                AgreementCandidate.status.in_(["SIGNING", "SUBMITTED", "ACTIVE", "SUPERSEDED"]),
                AgreementTerm.milestone_id == milestone_id,
            )
            .limit(1)
        )
        is not None
    )


def task_view(task):
    return TaskView(
        id=task.id,
        milestoneId=task.milestone_id,
        assigneeId=task.assignee_id,
        title=task.title,
        description=task.description,
        dueDate=task.due_date,
        acceptanceCriteria=task.acceptance_criteria,
        status=task.status,
        revision=task.revision,
    )


@router.get("/tasks/{task_id}", response_model=TaskView)
def get_task(task_id: UUID, identity: Actor = Depends(actor), db: Session = Depends(database)):
    task = db.get(Task, task_id)
    if task is None:
        raise missing()
    project_access(db, task.project_id, identity)
    return task_view(task)


@router.get("/proposals/{proposal_id}", response_model=ProposalView)
def get_proposal(
    proposal_id: UUID, identity: Actor = Depends(actor), db: Session = Depends(database)
):
    proposal = db.get(Proposal, proposal_id)
    if proposal is None:
        raise missing()
    project_access(db, proposal.project_id, identity)
    return proposal_view(db, proposal)


@router.post("/projects/{project_id}/milestones", response_model=MilestoneView, status_code=201)
def create_milestone(
    project_id: UUID,
    payload: MilestoneCreate,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lead=True, lock=True)
    if project.status == "ARCHIVED":
        raise conflict("Archived projects cannot revise milestones.")
    funded = request.app.state.registry.funded_snapshot(project)["milestones"]
    m = payload.milestone
    if m.milestoneId in funded:
        raise conflict("Funded milestone terms are immutable.")
    if m.token != project.token_address:
        raise APIError(422, "TOKEN_MISMATCH", "Use the immutable project token.")
    payees = set(
        db.scalars(
            select(ProjectParty.wallet_address).where(
                ProjectParty.project_id == project.id, ProjectParty.role == "CONTRIBUTOR"
            )
        )
    )
    if any(a.payee not in payees for a in m.allocations):
        raise APIError(422, "PAYEE_MISMATCH", "Allocations must belong to project contributors.")
    latest = (
        db.scalar(
            select(func.max(MilestoneDraft.revision)).where(
                MilestoneDraft.project_id == project.id,
                MilestoneDraft.milestone_id == m.milestoneId,
            )
        )
        or 0
    )
    if latest != payload.expectedRevision:
        raise conflict("The milestone draft revision is stale.")
    row = MilestoneDraft(
        project_id=project.id,
        milestone_id=m.milestoneId,
        revision=latest + 1,
        payload=m.model_dump(),
        created_by=identity.user.id,
    )
    db.add(row)
    db.flush()
    return MilestoneView(
        id=row.id,
        revision=row.revision,
        milestone=m,
        requiresAmendment=int(project.active_version) > 0,
    )


@router.get("/projects/{project_id}/milestones", response_model=Page[MilestoneView])
def list_milestones(
    project_id: UUID,
    cursor: UUID | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    query = select(MilestoneDraft).where(MilestoneDraft.project_id == project.id)
    if cursor:
        query = query.where(MilestoneDraft.id > cursor)
    rows = list(db.scalars(query.order_by(MilestoneDraft.id).limit(limit + 1)))
    return Page(
        items=[
            MilestoneView(
                id=m.id,
                revision=m.revision,
                milestone=m.payload,
                requiresAmendment=int(project.active_version) > 0,
            )
            for m in rows[:limit]
        ],
        nextCursor=rows[limit - 1].id if len(rows) > limit else None,
    )


@router.post("/projects/{project_id}/tasks", response_model=TaskView, status_code=201)
def create_task(
    project_id: UUID,
    payload: TaskCreate,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lead=True, lock=True)
    if project.status == "ARCHIVED":
        raise conflict("Archived projects cannot create tasks.")
    known_milestone(db, project, payload.milestoneId)
    contributor(db, project, payload.assigneeId)
    task = Task(
        project_id=project.id,
        milestone_id=payload.milestoneId,
        assignee_id=payload.assigneeId,
        title=payload.title,
        description=payload.description,
        due_date=payload.dueDate,
        acceptance_criteria=payload.acceptanceCriteria,
    )
    db.scalar(select(func.set_config("guildflow.actor", str(identity.user.id), True)))
    db.add(task)
    db.flush()
    return task_view(task)


@router.get("/projects/{project_id}/tasks", response_model=Page[TaskView])
def list_tasks(
    project_id: UUID,
    cursor: UUID | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    query = select(Task).where(Task.project_id == project.id)
    if cursor:
        query = query.where(Task.id > cursor)
    rows = list(db.scalars(query.order_by(Task.id).limit(limit + 1)))
    return Page(
        items=[task_view(t) for t in rows[:limit]],
        nextCursor=rows[limit - 1].id if len(rows) > limit else None,
    )


@router.patch("/tasks/{task_id}", response_model=TaskView)
def update_task(
    task_id: UUID,
    payload: TaskUpdate,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    task = db.get(Task, task_id)
    if task is None:
        raise missing()
    project = project_access(db, task.project_id, identity, lock=True)
    db.refresh(task, with_for_update=True)
    if project.status == "ARCHIVED" or task.revision != payload.expectedRevision:
        raise conflict("The task revision is stale or project is archived.")
    db.scalar(select(func.set_config("guildflow.actor", str(identity.user.id), True)))
    if payload.status is not None:
        if task.assignee_id != identity.user.id:
            raise APIError(403, "FORBIDDEN", "Only the assignee updates task coordination status.")
    edits = {
        k: v
        for k, v in payload.model_dump(exclude={"status", "expectedRevision"}).items()
        if v is not None or (k == "dueDate" and k in payload.model_fields_set)
    }
    if not edits and payload.status is None:
        raise conflict("No changes requested.")
    if edits:
        if identity.user.id != project.lead_user_id:
            raise APIError(403, "FORBIDDEN", "Only the lead edits unsigned task metadata.")
        if signed_milestone(db, project, task.milestone_id):
            raise conflict("Signed task criteria/assignment remain pinned; propose an amendment.")
        if "assigneeId" in edits:
            contributor(db, project, edits["assigneeId"])
            task.assignee_id = edits["assigneeId"]
        if "description" in edits:
            task.description = edits["description"]
        if "dueDate" in edits:
            task.due_date = edits["dueDate"]
        if "title" in edits:
            task.title = edits["title"]
        if "acceptanceCriteria" in edits:
            task.acceptance_criteria = edits["acceptanceCriteria"]
    if payload.status is not None:
        task.status = payload.status
    task.revision += 1
    return task_view(task)


def proposal_view(db, row):
    votes = list(db.scalars(select(Vote).where(Vote.proposal_id == row.id).order_by(Vote.voter_id)))
    return ProposalView(
        id=row.id,
        type=row.kind,
        baseVersion=str(int(row.base_version)),
        changes=row.changes,
        rationale=row.rationale,
        status=row.status,
        electorate=[UUID(v) for v in row.electorate],
        votes=[VoteView(voterId=v.voter_id, vote=v.vote, note=v.note) for v in votes],
    )


@router.post("/projects/{project_id}/proposals", response_model=ProposalView, status_code=201)
def create_proposal(
    project_id: UUID,
    payload: ProposalCreate,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    party = db.get(ProjectParty, (project.id, identity.user.id))
    if party is None or party.role not in {"CLIENT", "CONTRIBUTOR"}:
        raise APIError(403, "FORBIDDEN", "Client/contributor proposal authority is required.")
    snapshot = request.app.state.registry.snapshot(project, confirmed=True)
    if (
        int(payload.baseVersion) != snapshot["version"]
        or int(project.active_version) != snapshot["version"]
    ):
        raise conflict("The proposal base version is stale; reconcile first.")
    funded = request.app.state.registry.funded_snapshot(project)["milestones"]
    old = active_manifest(db, project) or {}
    old_milestones = {m["milestoneId"]: m for m in old.get("milestones", [])}
    changed = payload.changes
    if funded and (
        changed.scope is not None
        and changed.scope != old.get("scope")
        or changed.acceptanceCriteria is not None
        and changed.acceptanceCriteria != old.get("acceptanceCriteria")
    ):
        raise conflict("Funded project scope is pinned.")
    for m in changed.milestones:
        if m.token != project.token_address:
            raise APIError(422, "TOKEN_MISMATCH", "Use the project token.")
        for a in m.allocations:
            if a.payee not in db.scalars(
                select(ProjectParty.wallet_address).where(
                    ProjectParty.project_id == project.id, ProjectParty.role == "CONTRIBUTOR"
                )
            ):
                raise APIError(422, "PAYEE_MISMATCH", "Use fixed contributors.")
        if m.milestoneId in funded and old_milestones.get(m.milestoneId) != m.model_dump():
            raise conflict("Funded milestones cannot be revised.")
    if set(changed.removeMilestoneIds) & set(funded):
        raise conflict("Funded milestones cannot be removed.")
    electorate = list(
        db.scalars(
            select(ProjectParty.user_id)
            .where(ProjectParty.project_id == project.id, ProjectParty.role == "CONTRIBUTOR")
            .order_by(ProjectParty.user_id)
        )
    )
    if not 2 <= len(electorate) <= 5:
        raise conflict("Assign the full contributor set first.")
    row = Proposal(
        project_id=project.id,
        created_by=identity.user.id,
        base_version=int(payload.baseVersion),
        kind=payload.type,
        changes=changed.model_dump(),
        rationale=payload.rationale,
        electorate=[str(u) for u in electorate],
    )
    db.add(row)
    db.flush()
    return proposal_view(db, row)


@router.get("/projects/{project_id}/proposals", response_model=Page[ProposalView])
def list_proposals(
    project_id: UUID,
    cursor: UUID | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    query = select(Proposal).where(Proposal.project_id == project.id)
    if cursor:
        query = query.where(Proposal.id > cursor)
    rows = list(db.scalars(query.order_by(Proposal.id).limit(limit + 1)))
    return Page(
        items=[proposal_view(db, p) for p in rows[:limit]],
        nextCursor=rows[limit - 1].id if len(rows) > limit else None,
    )


@router.post("/proposals/{proposal_id}/votes", response_model=ProposalView)
def vote(
    proposal_id: UUID,
    payload: VoteInput,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    proposal = db.get(Proposal, proposal_id)
    if proposal is None:
        raise missing()
    project = project_access(db, proposal.project_id, identity, lock=True)
    db.refresh(proposal, with_for_update=True)
    contributor(db, project, identity.user.id)
    if str(identity.user.id) not in proposal.electorate:
        raise APIError(403, "FORBIDDEN", "Only the proposal electorate may vote.")
    current = request.app.state.registry.snapshot(project, confirmed=True)["version"]
    electorate = {
        str(u)
        for u in db.scalars(
            select(ProjectParty.user_id).where(
                ProjectParty.project_id == project.id, ProjectParty.role == "CONTRIBUTOR"
            )
        )
    }
    if (
        proposal.status in {"APPLIED", "STALE"}
        or int(proposal.base_version) != current
        or electorate != set(proposal.electorate)
    ):
        raise conflict("The proposal is no longer open for advisory votes.")
    row = db.get(Vote, (proposal.id, identity.user.id))
    # The locked project and refreshed proposal still have to pass the stale checks above.
    if row is not None and row.vote == payload.vote and row.note == payload.note:
        return proposal_view(db, proposal)
    if row is None:
        row = Vote(proposal_id=proposal.id, voter_id=identity.user.id)
        db.add(row)
    row.vote = payload.vote
    row.note = payload.note
    row.updated_at = datetime.now(UTC)
    db.flush()
    choices = list(db.scalars(select(Vote.vote).where(Vote.proposal_id == proposal.id)))
    proposal.status = (
        "APPROVED"
        if choices.count("YES") * 2 > len(electorate)
        else "REJECTED"
        if choices.count("NO") * 2 > len(electorate)
        else "OPEN"
    )
    return proposal_view(db, proposal)
