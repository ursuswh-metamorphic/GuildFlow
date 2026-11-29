import hashlib
import io
import json
import zipfile
from uuid import UUID

from eth_hash.auto import keccak
from fastapi import APIRouter, Depends, File, Form, Header, Query, Request, UploadFile
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agreements.models import AgreementCandidate
from app.api.schemas import ConfirmationRequest
from app.auth.dependencies import Actor, actor, mutation
from app.core.db import database
from app.core.errors import APIError, conflict, missing
from app.evidence import service
from app.evidence.models import Evidence, EvidenceBatch, EvidenceProof
from app.evidence.schemas import (
    BatchCreate,
    BatchView,
    EvidenceImport,
    EvidencePage,
    EvidenceView,
    ProofCheck,
    ProofResult,
)
from app.integrations.models import GithubBinding, GithubIntegration
from app.projects.access import project_access
from app.protocol.hashing import canonical_bytes, evidence_leaf, verify_proof
from app.protocol.schemas import Bytes32
from app.settlement.chain import confirm_anchor
from app.settlement.models import ChainEvent, DisputeDocument
from app.work_items.models import Proposal, Vote

router = APIRouter(prefix="/api/v1", tags=["private evidence"])


@router.post("/projects/{project_id}/evidence/import", response_model=EvidenceView, status_code=201)
def import_pull(
    project_id: UUID,
    payload: EvidenceImport,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    service.task_scope(db, project, payload.taskId, identity.user.id)
    integration = db.get(GithubIntegration, payload.integrationId)
    if not integration or integration.project_id != project.id:
        raise missing()
    binding = db.scalar(
        select(GithubBinding).where(
            GithubBinding.integration_id == integration.id,
            GithubBinding.pull_number == payload.pullNumber,
            GithubBinding.task_id == payload.taskId,
            GithubBinding.contributor_id == identity.user.id,
        )
    )
    if binding is None:
        binding = GithubBinding(
            integration_id=integration.id,
            pull_number=payload.pullNumber,
            task_id=payload.taskId,
            contributor_id=identity.user.id,
            summary=payload.summary,
        )
        db.add(binding)
        db.flush()
    row = service.collect_pull(
        db, project, binding, request.app.state.github, request.app.state.settings
    )
    return service.view(row)


@router.post("/projects/{project_id}/evidence/upload", response_model=EvidenceView, status_code=201)
def upload(
    project_id: UUID,
    request: Request,
    taskId: UUID = Form(),
    file: UploadFile = File(),
    summary: str = Form(default="", max_length=2000),
    supersedes: str | None = Form(default=None, pattern=r"^0x[0-9a-f]{64}$"),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    task, party = service.task_scope(db, project, taskId, identity.user.id)
    raw = file.file.read(65537)
    if len(raw) > 65536:
        raise APIError(413, "UPLOAD_TOO_LARGE", "Plain-text evidence is limited to 64 KiB.")
    if file.content_type != "text/plain" or b"\x00" in raw:
        raise APIError(
            422,
            "UNSUPPORTED_UPLOAD",
            "Only inert UTF-8 plain text is supported until file scanning is configured.",
        )
    try:
        text = raw.decode("utf-8")
        if text.lstrip().lower().startswith(("<!doctype html", "<html", "<script", "<?xml")):
            raise ValueError("Active document")
    except UnicodeDecodeError:
        raise APIError(422, "UNSUPPORTED_UPLOAD", "Upload UTF-8 plain text.") from None
    except ValueError:
        raise APIError(
            422, "UNSUPPORTED_UPLOAD", "Active document types are unsupported."
        ) from None
    if (
        not idempotency_key
        or not 16 <= len(idempotency_key) <= 128
        or any(not 33 <= ord(c) <= 126 for c in idempotency_key)
    ):
        raise APIError(
            422, "IDEMPOTENCY_KEY_REQUIRED", "Use a printable 16–128 character Idempotency-Key."
        )
    source_id = (
        "upload:"
        + hashlib.sha256((str(identity.user.id) + ":" + idempotency_key).encode()).hexdigest()
    )
    request_hash = (
        "0x"
        + keccak(
            canonical_bytes(
                {
                    "projectId": str(project.id),
                    "taskId": str(task.id),
                    "contentHash": "0x" + keccak(raw).hex(),
                    "summary": summary,
                    "supersedes": supersedes,
                }
            )
        ).hex()
    )
    previous = db.scalar(
        select(Evidence).where(
            Evidence.contributor_id == identity.user.id, Evidence.source_id == source_id
        )
    )
    if previous:
        if previous.source_metadata.get("requestHash") != request_hash:
            raise conflict("The upload idempotency key was reused for a different payload.")
        return service.view(previous)
    row = service.record(
        db,
        project,
        task,
        party,
        raw,
        request.app.state.settings,
        "UPLOAD",
        source_id,
        "1",
        None,
        "RECORDED",
        summary,
        {
            "mediaType": "text/plain",
            "claimLimit": "User-supplied bytes, not source verified.",
            "requestHash": request_hash,
        },
        supersedes,
    )
    return service.view(row)


@router.get("/projects/{project_id}/evidence", response_model=EvidencePage)
def list_records(
    project_id: UUID,
    cursor: str | None = Query(default=None, pattern=r"^0x[0-9a-f]{64}$"),
    limit: int = Query(default=20, ge=1, le=100),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    query = select(Evidence).where(Evidence.project_id == project.id)
    if cursor:
        query = query.where(Evidence.id > cursor)
    rows = list(db.scalars(query.order_by(Evidence.id).limit(limit + 1)))
    # Evidence cursors are bytes32, unlike UUID workspace cursors.
    return {
        "items": [service.view(r) for r in rows[:limit]],
        "nextCursor": rows[limit - 1].id if len(rows) > limit else None,
    }


@router.post("/projects/{project_id}/evidence/batches", response_model=BatchView, status_code=201)
def build_batch(
    project_id: UUID,
    payload: BatchCreate,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    return service.batch_view(
        db, project, service.batch(db, project, identity.user.id, payload.recordIds)
    )


@router.get("/evidence/{evidence_id}/snapshot")
def snapshot(
    evidence_id: Bytes32,
    request: Request,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    row = db.get(Evidence, evidence_id)
    if row is None:
        raise missing()
    project_access(db, row.project_id, identity)
    raw = service.snapshot_bytes(request.app.state.settings, row)
    return Response(
        raw,
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": f'attachment; filename="{row.id}.bin"',
            "X-Content-Type-Options": "nosniff",
        },
    )


def verified_batch(db, project, row, registry):
    from app.reconciliation.service import canonical_anchor

    event = canonical_anchor(db, project, row)
    view = service.batch_view(db, project, row)
    tx_hash = event.tx_hash if event else row.confirmed_tx
    digest = event.block_hash if event else row.confirmed_block_hash
    if row.status == "REORGED" and event is None:
        return {**view, "status": "REORGED", "txHash": None, "blockNumber": None, "blockHash": None}
    if tx_hash:
        confirmation = confirm_anchor(registry, project, row, tx_hash)
        if confirmation is None or confirmation["blockHash"] != digest:
            raise APIError(
                503, "ANCHOR_UNAVAILABLE", "The stored anchor needs canonical-chain reconciliation."
            )
        view.update(
            status="CONFIRMED",
            txHash=tx_hash,
            blockNumber=confirmation["blockNumber"],
            blockHash=digest,
        )
    return view


@router.get("/evidence/{evidence_id}/proof", response_model=BatchView)
def proof(
    evidence_id: Bytes32,
    request: Request,
    batchId: UUID | None = None,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    row = db.get(Evidence, evidence_id)
    if row is None:
        raise missing()
    project = project_access(db, row.project_id, identity)
    query = (
        select(EvidenceBatch).join(EvidenceProof).where(EvidenceProof.evidence_id == evidence_id)
    )
    if batchId:
        query = query.where(EvidenceBatch.id == batchId)
    result = db.scalar(query.order_by(EvidenceBatch.created_at.desc()).limit(1))
    if result is None:
        raise missing()
    return verified_batch(db, project, result, request.app.state.registry)


@router.post("/evidence/batches/{batch_id}/confirm", response_model=BatchView)
def confirm_batch(
    batch_id: UUID,
    payload: ConfirmationRequest,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    row = db.get(EvidenceBatch, batch_id)
    if row is None:
        raise missing()
    project = project_access(db, row.project_id, identity, lock=True)
    if row.confirmed_tx and row.confirmed_tx != payload.txHash:
        raise APIError(
            409,
            "ANCHOR_ALREADY_CONFIRMED",
            "This batch already has a confirmed anchor transaction.",
        )
    confirmation = confirm_anchor(request.app.state.registry, project, row, payload.txHash)
    if confirmation:
        row.status = "CONFIRMED"
        row.confirmed_tx = payload.txHash
        row.confirmed_block = confirmation["blockNumber"]
        row.confirmed_block_hash = confirmation["blockHash"]
    return service.batch_view(db, project, row)


@router.post("/evidence/verify", response_model=ProofResult)
def verify(
    payload: ProofCheck,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    row = db.get(EvidenceBatch, payload.batchId)
    if row is None:
        raise missing()
    project = project_access(db, row.project_id, identity)
    canonical = canonical_bytes(payload.record.model_dump())
    digest = keccak(canonical)
    valid = (
        payload.record.projectId == project.chain_project_id
        and payload.record.milestoneId == row.milestone_id
        and payload.record.contributor == row.contributor_wallet
        and verify_proof(
            evidence_leaf(digest),
            [bytes.fromhex(v[2:]) for v in payload.proof],
            bytes.fromhex(row.root[2:]),
        )
    )
    anchored = False
    if row.confirmed_tx:
        anchored = (
            verified_batch(db, project, row, request.app.state.registry)["status"] == "CONFIRMED"
        )
    return ProofResult(integrityValid=valid, anchorConfirmed=anchored)


@router.get("/projects/{project_id}/evidence/export")
def export(
    project_id: UUID,
    request: Request,
    includeSnapshots: bool = False,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    records = list(
        db.scalars(
            select(Evidence)
            .where(Evidence.project_id == project.id)
            .order_by(Evidence.id)
            .limit(101)
        )
    )
    if len(records) > 100:
        raise APIError(422, "EXPORT_QUOTA", "Export at most 100 records in this MVP package.")
    batches = list(
        db.scalars(select(EvidenceBatch).where(EvidenceBatch.project_id == project.id).limit(101))
    )
    if len(batches) > 100:
        raise APIError(422, "EXPORT_QUOTA", "Export at most 100 batches.")
    agreements = list(
        db.scalars(select(AgreementCandidate).where(AgreementCandidate.project_id == project.id))
    )
    from app.agreements.service import view as agreement_view

    proposals = list(
        db.scalars(select(Proposal).where(Proposal.project_id == project.id).limit(101))
    )
    documents = list(
        db.scalars(
            select(DisputeDocument).where(DisputeDocument.project_id == project.id).limit(101)
        )
    )
    observations = list(
        db.scalars(select(ChainEvent).where(ChainEvent.project_id == project.id).limit(1001))
    )
    if (
        len(proposals) > 100
        or len(documents) > 100
        or len(observations) > 1000
        or len(agreements) > 100
    ):
        raise APIError(422, "EXPORT_QUOTA", "Export exceeds the bounded project context quota.")

    manifest = {
        "environment": request.app.state.settings.environment,
        "chainId": project.chain_id,
        "projectId": project.chain_project_id,
        "agreements": [agreement_view(db, a).model_dump(mode="json") for a in agreements],
        "proposals": [
            {
                "id": str(p.id),
                "baseVersion": str(p.base_version),
                "type": p.kind,
                "changes": p.changes,
                "rationale": p.rationale,
                "status": p.status,
                "electorate": p.electorate,
                "votes": [
                    {"voterId": str(v.voter_id), "vote": v.vote, "note": v.note}
                    for v in db.scalars(select(Vote).where(Vote.proposal_id == p.id))
                ],
            }
            for p in proposals
        ],
        "disputeDocuments": [
            {"id": str(d.id), "kind": d.kind, "hash": d.digest, "canonicalDocument": d.canonical}
            for d in documents
        ],
        "chainObservations": [
            {
                "txHash": e.tx_hash,
                "logIndex": e.log_index,
                "blockNumber": e.block_number,
                "blockHash": e.block_hash,
                "contract": e.contract_address,
                "event": e.event_name,
                "decoded": e.decoded,
                "orphaned": e.orphaned,
            }
            for e in observations
        ],
        "chainHistoryCoverage": "API-confirmed observations only; "
        "independently query the chain for external transactions.",
        "batches": [verified_batch(db, project, b, request.app.state.registry) for b in batches],
        "snapshots": [
            {
                "id": e.id,
                "contentHash": e.content_hash,
                "included": includeSnapshots,
                "missingOrOmitted": not includeSnapshots,
            }
            for e in records
        ],
        "warning": "Integrity/anchor verification does not prove authorship or quality. "
        "Acceptance is separate.",
    }
    output = io.BytesIO()
    size = 0
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as package:
        package.writestr(
            "manifest.json", json.dumps(manifest, default=str, ensure_ascii=False, indent=2)
        )
        package.writestr(
            "VERIFY.txt",
            "Use scripts/verify-evidence.mjs against a trusted registry/chain.\n",
        )
        if includeSnapshots:
            for row in records:
                raw = service.snapshot_bytes(request.app.state.settings, row)
                size += len(raw)
                if size > 10_000_000:
                    raise APIError(422, "EXPORT_QUOTA", "Snapshot export exceeds 10 MB.")
                package.writestr("snapshots/" + row.id + ".bin", raw)
    return Response(
        output.getvalue(),
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="guildflow-{project.id}.zip"',
            "X-Content-Type-Options": "nosniff",
        },
    )
