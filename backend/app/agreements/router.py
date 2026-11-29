from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agreements import service
from app.agreements.models import AgreementCandidate
from app.api.schemas import (
    ActivationView,
    AgreementImport,
    AgreementView,
    ConfirmationRequest,
    ConfirmationView,
    FreezeRequest,
    Page,
    SignatureRequest,
)
from app.auth.dependencies import Actor, actor, mutation
from app.core.db import database
from app.projects.access import project_access

router = APIRouter(prefix="/api/v1", tags=["agreements"])


@router.post(
    "/projects/{project_id}/agreements/import", response_model=AgreementView, status_code=201
)
def import_manifest(
    project_id: UUID,
    payload: AgreementImport,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    return service.view(
        db, service.import_confirmed(db, project, payload.manifest, request.app.state.registry)
    )


@router.post(
    "/projects/{project_id}/agreements/freeze", response_model=AgreementView, status_code=201
)
def freeze(
    project_id: UUID,
    payload: FreezeRequest,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lead=True, lock=True)
    candidate = service.freeze(
        db, project, payload, request.app.state.registry, request.app.state.settings
    )
    return service.view(db, candidate)


@router.get("/projects/{project_id}/agreements", response_model=Page[AgreementView])
def list_agreements(
    project_id: UUID,
    request: Request,
    cursor: UUID | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    if int(project.active_version):
        request.app.state.registry.verify_project_projection(db, project)
    query = select(AgreementCandidate).where(AgreementCandidate.project_id == project.id)
    if cursor:
        query = query.where(AgreementCandidate.id > cursor)
    rows = list(db.scalars(query.order_by(AgreementCandidate.id).limit(limit + 1)).all())
    return Page(
        items=[service.view(db, c) for c in rows[:limit]],
        nextCursor=rows[limit - 1].id if len(rows) > limit else None,
    )


@router.post("/agreements/{candidate_id}/signatures", response_model=AgreementView)
def signature(
    candidate_id: UUID,
    payload: SignatureRequest,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    candidate, project = service.candidate_access(db, candidate_id, identity, lock=True)
    service.collect_signature(db, candidate, project, payload, identity, request.app.state.registry)
    return service.view(db, candidate)


@router.get("/agreements/{candidate_id}/activation", response_model=ActivationView)
def activation(
    candidate_id: UUID,
    request: Request,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    candidate, project = service.candidate_access(db, candidate_id, identity)
    data, sender, gas = service.build_activation(
        db, candidate, project, identity, request.app.state.registry
    )
    return ActivationView(
        agreementId=candidate.id,
        chainId=project.chain_id,
        to=project.registry_address,
        data=data,
        expectedFrom=sender,
        gasEstimate=gas,
        summary={
            "action": "ACTIVATE",
            "version": str(int(candidate.version)),
            "manifestHash": candidate.manifest_hash,
            "termsRoot": candidate.terms_root,
        },
    )


@router.post("/agreements/{candidate_id}/confirm", response_model=ConfirmationView)
def confirmation(
    candidate_id: UUID,
    payload: ConfirmationRequest,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    candidate, project = service.candidate_access(db, candidate_id, identity, lock=True)
    confirmed = service.confirm(db, candidate, project, payload.txHash, request.app.state.registry)
    return ConfirmationView(
        status="confirmed" if confirmed else "pending", agreement=service.view(db, candidate)
    )
