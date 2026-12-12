from uuid import UUID

from eth_hash.auto import keccak
from fastapi import APIRouter, Depends, Header, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.schemas import ConfirmationRequest, Page
from app.auth.dependencies import Actor, actor, mutation
from app.core.db import database
from app.core.errors import APIError, conflict, missing
from app.evidence.models import Evidence
from app.projects.access import project_access
from app.protocol.hashing import canonical_bytes
from app.protocol.schemas import Address, Bytes32
from app.settlement import chain, service
from app.settlement.models import DisputeDocument, ExecutionReview, TransactionIntent
from app.settlement.orchestration import ExecutionReviewCreate, ExecutionReviewView, prepare_review
from app.settlement.orchestration import view as execution_review_view
from app.settlement.schemas import (
    DisputeDraft,
    DisputePage,
    DocumentView,
    IntentCreate,
    IntentView,
    SettlementView,
)

router = APIRouter(prefix="/api/v1", tags=["protected settlement"])


@router.get("/projects/{project_id}/execution-reviews", response_model=list[ExecutionReviewView])
def execution_reviews(
    project_id: UUID, identity: Actor = Depends(actor), db: Session = Depends(database)
):
    project_access(db, project_id, identity)
    return [
        execution_review_view(row)
        for row in db.scalars(
            select(ExecutionReview)
            .where(ExecutionReview.project_id == project_id)
            .order_by(ExecutionReview.created_at.desc(), ExecutionReview.id)
            .limit(50)
        )
    ]


@router.post(
    "/projects/{project_id}/execution-reviews", response_model=ExecutionReviewView, status_code=201
)
def execution_review(
    project_id: UUID,
    payload: ExecutionReviewCreate,
    request: Request,
    idempotency_key: UUID = Header(alias="Idempotency-Key"),
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    return prepare_review(
        db, project_id, identity, request.app.state.registry, payload, idempotency_key
    )


@router.post("/projects/{project_id}/execution-reviews/{review_id}/execute")
def disabled_execution(
    project_id: UUID,
    review_id: UUID,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project_access(db, project_id, identity)
    row = db.get(ExecutionReview, review_id)
    if row is None or row.project_id != project_id:
        raise missing()
    raise APIError(
        403, "PRODUCT_EXECUTOR_DISABLED", "Review-only; separate execution authorization required."
    )


@router.get("/projects/{project_id}/settlement", response_model=SettlementView)
def settlement(
    project_id: UUID,
    request: Request,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    return chain.settlement_snapshot(request.app.state.registry, project)


@router.post("/projects/{project_id}/tx-intents", response_model=IntentView, status_code=201)
def prepare(
    project_id: UUID,
    payload: IntentCreate,
    request: Request,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    return service.intent_view(
        db,
        service.create_intent(
            db, project, payload, identity, request.app.state.registry, idempotency_key
        ),
    )


def accessible_intent(db, intent_id, identity, lock=False):
    row = db.get(TransactionIntent, intent_id)
    if row is None:
        raise missing()
    project = project_access(db, row.project_id, identity, lock=lock)
    if lock:
        db.refresh(row, with_for_update=True)
    return row, project


@router.post("/tx-intents/{intent_id}/broadcast", response_model=IntentView)
def broadcast(
    intent_id: UUID,
    payload: ConfirmationRequest,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    row, project = accessible_intent(db, intent_id, identity, True)
    if row.actor_id != identity.user.id:
        raise APIError(
            403, "INTENT_ACTOR_REQUIRED", "Only the intent actor submits its transaction hash."
        )
    status = service.confirm_intent(db, project, row, payload.txHash, request.app.state.registry)
    value = service.intent_view(db, row)
    if status == "UNKNOWN":
        value["status"] = "UNKNOWN"
    return value


@router.get("/tx-intents/{intent_id}", response_model=IntentView)
def get_intent(
    intent_id: UUID,
    request: Request,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    row, project = accessible_intent(db, intent_id, identity, True)
    service.refresh_intent(db, project, row, request.app.state.registry)
    return service.intent_view(db, row)


@router.post("/tx-intents/{intent_id}/replacement", response_model=IntentView)
def replacement(
    intent_id: UUID,
    payload: ConfirmationRequest,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    row, project = accessible_intent(db, intent_id, identity, True)
    if row.actor_id != identity.user.id:
        raise APIError(
            403, "INTENT_ACTOR_REQUIRED", "Only the intent actor recovers its replacement."
        )
    service.actor_party(db, project, identity)
    service.recover_replacement(db, project, row, payload.txHash, request.app.state.registry)
    return service.intent_view(db, row)


def document(db, project, payload, identity, rpc, kind):
    party = service.actor_party(db, project, identity)
    state = chain.settlement_snapshot(rpc, project)
    m = next((m for m in state["milestones"] if m["milestoneId"] == payload.milestoneId), None)
    t = next((t for t in m["tranches"] if t["payee"] == payload.payee), None) if m else None
    if not t:
        raise missing()
    if kind in {"REASON", "RESPONSE"}:
        if party.role != "CLIENT" and party.wallet_address != payload.payee:
            raise APIError(
                403, "DISPUTE_PARTY_REQUIRED", "Only client or this payee may draft a dispute."
            )
        allowed = {"DISPUTED"} if kind == "RESPONSE" else {"SUBMITTED", "ACCEPTED"}
        if t["state"] not in allowed:
            raise conflict("Only a submitted/accepted tranche can be disputed.")
        if payload.awardPayeeUnits is not None:
            raise APIError(422, "INVALID_REASON", "A reason does not choose a resolver award.")
    else:
        if party.role != "RESOLVER":
            raise APIError(
                403, "RESOLVER_REQUIRED", "Only the fixed resolver may draft a decision."
            )
        if t["state"] != "DISPUTED":
            raise conflict("Only a disputed tranche may be resolved.")
        if payload.awardPayeeUnits is None or not 0 <= int(payload.awardPayeeUnits) <= int(
            t["amount"]
        ):
            raise APIError(422, "INVALID_AWARD", "The award must fit the disputed tranche.")
    references = []
    for eid in sorted(set(payload.evidenceIds)):
        evidence = db.get(Evidence, eid)
        if evidence is None or evidence.project_id != project.id:
            raise missing()
        references.append({"evidenceId": evidence.id, "recordHash": evidence.record_hash})
    canonical = canonical_bytes(
        {
            "schemaVersion": "1",
            "documentType": kind,
            "chainId": str(project.chain_id),
            "escrow": project.escrow_address,
            "projectId": project.chain_project_id,
            "milestoneId": payload.milestoneId,
            "payee": payload.payee,
            "actor": party.wallet_address,
            "submissionRoot": t["submissionRoot"],
            "reasonHash": t["reasonHash"] if kind != "REASON" else None,
            "rationale": payload.rationale,
            "awardPayeeUnits": payload.awardPayeeUnits,
            "references": references,
        }
    ).decode()
    row = DisputeDocument(
        project_id=project.id,
        milestone_id=payload.milestoneId,
        payee=payload.payee,
        kind=kind,
        created_by=identity.user.id,
        canonical=canonical,
        digest="0x" + keccak(canonical.encode()).hex(),
    )
    db.add(row)
    db.flush()
    return DocumentView(id=row.id, kind=row.kind, hash=row.digest, canonicalDocument=canonical)


@router.post("/projects/{project_id}/disputes/draft", response_model=DocumentView, status_code=201)
def reason(
    project_id: UUID,
    payload: DisputeDraft,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    return document(db, project, payload, identity, request.app.state.registry, "REASON")


@router.post(
    "/projects/{project_id}/disputes/response-draft", response_model=DocumentView, status_code=201
)
def response_statement(
    project_id: UUID,
    payload: DisputeDraft,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    return document(db, project, payload, identity, request.app.state.registry, "RESPONSE")


@router.get("/projects/{project_id}/disputes/documents", response_model=Page[DocumentView])
def documents(
    project_id: UUID,
    milestoneId: Bytes32,
    payee: Address,
    cursor: UUID | None = None,
    limit: int = 100,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    limit = max(1, min(limit, 100))
    query = select(DisputeDocument).where(
        DisputeDocument.project_id == project.id,
        DisputeDocument.milestone_id == milestoneId,
        DisputeDocument.payee == payee,
    )
    if cursor:
        query = query.where(DisputeDocument.id > cursor)
    rows = db.scalars(query.order_by(DisputeDocument.id).limit(limit + 1)).all()
    return Page(
        items=[
            DocumentView(id=row.id, kind=row.kind, hash=row.digest, canonicalDocument=row.canonical)
            for row in rows[:limit]
        ],
        nextCursor=rows[limit - 1].id if len(rows) > limit else None,
    )


@router.post(
    "/projects/{project_id}/disputes/decision-draft", response_model=DocumentView, status_code=201
)
def decision(
    project_id: UUID,
    payload: DisputeDraft,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    return document(db, project, payload, identity, request.app.state.registry, "DECISION")


@router.post("/disputes/{dispute_id}/decision-draft", response_model=DocumentView, status_code=201)
def decision_for_reason(
    dispute_id: UUID,
    payload: DisputeDraft,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    row = db.get(DisputeDocument, dispute_id)
    if row is None or row.kind != "REASON":
        raise missing()
    project = project_access(db, row.project_id, identity, lock=True)
    if row.milestone_id != payload.milestoneId or row.payee != payload.payee:
        raise conflict("The decision must address this exact dispute.")
    return document(db, project, payload, identity, request.app.state.registry, "DECISION")


@router.get("/projects/{project_id}/disputes", response_model=DisputePage)
def disputes(
    project_id: UUID,
    request: Request,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    state = chain.settlement_snapshot(request.app.state.registry, project)
    result = []
    for m in state["milestones"]:
        for t in m["tranches"]:
            if int(t["reasonHash"], 16):
                reason = db.scalar(
                    select(DisputeDocument)
                    .where(
                        DisputeDocument.project_id == project.id,
                        DisputeDocument.kind == "REASON",
                        DisputeDocument.digest == t["reasonHash"],
                    )
                    .limit(1)
                )
                result.append(
                    {
                        "id": reason.id if reason else None,
                        "milestoneId": m["milestoneId"],
                        "tranche": t,
                        "reasonDocumentMissing": reason is None,
                    }
                )
    return {
        "items": result,
        "nextCursor": None,
        "confirmedBlock": state["confirmedBlock"],
        "blockHash": state["blockHash"],
    }


@router.get("/disputes/{dispute_id}/export")
def export_dispute(
    dispute_id: UUID,
    request: Request,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    row = db.get(DisputeDocument, dispute_id)
    if row is None:
        raise missing()
    project = project_access(db, row.project_id, identity)
    from app.evidence.router import export

    return export(project.id, request, False, identity, db)
