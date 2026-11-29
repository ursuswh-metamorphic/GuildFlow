from datetime import datetime
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.schemas import Input, Page
from app.auth.dependencies import Actor, actor
from app.core.db import database
from app.projects.access import project_access
from app.protocol.schemas import Bytes32
from app.reconciliation.models import ChainSync
from app.settlement.models import ChainEvent

router = APIRouter(prefix="/api/v1", tags=["chain synchronization"])


class SyncView(Input):
    status: Literal["UNINDEXED", "SYNCING", "CURRENT", "NEEDS_MANIFEST", "REORGED", "UNAVAILABLE"]
    nextBlock: int | None = None
    confirmedThrough: int | None = None
    blockHash: Bytes32 | None = None
    targetBlock: int | None = None
    canonicalVersion: str | None = None
    missingManifestVersions: list[str] = []
    reorgCount: int = 0
    errorCode: str | None = None
    updatedAt: datetime | None = None


class EventView(Input):
    id: UUID
    contract: str
    txHash: Bytes32
    logIndex: int
    blockNumber: int
    blockHash: Bytes32
    event: str
    orphaned: bool
    raw: dict


@router.get("/projects/{project_id}/sync", response_model=SyncView)
def synchronization(
    project_id: UUID, identity: Actor = Depends(actor), db: Session = Depends(database)
):
    project = project_access(db, project_id, identity)
    state = db.get(ChainSync, project.id)
    if state is None:
        return SyncView(status="UNINDEXED")
    return SyncView(
        status=state.status,
        nextBlock=state.next_block,
        confirmedThrough=state.checkpoint_height,
        blockHash=state.checkpoint_hash,
        targetBlock=state.target_height,
        canonicalVersion=str(int(state.canonical_version)),
        missingManifestVersions=state.missing_manifests,
        reorgCount=state.reorg_count,
        errorCode=state.error_code,
        updatedAt=state.updated_at,
    )


@router.get("/projects/{project_id}/chain-events", response_model=Page[EventView])
def events(
    project_id: UUID,
    cursor: UUID | None = None,
    limit: int = Query(20, ge=1, le=100),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    query = select(ChainEvent).where(ChainEvent.project_id == project.id)
    if cursor:
        query = query.where(ChainEvent.id > cursor)
    rows = db.scalars(query.order_by(ChainEvent.id).limit(limit + 1)).all()
    return Page(
        items=[
            EventView(
                id=e.id,
                contract=e.contract_address,
                txHash=e.tx_hash,
                logIndex=e.log_index,
                blockNumber=e.block_number,
                blockHash=e.block_hash,
                event=e.event_name,
                orphaned=e.orphaned,
                raw=e.decoded,
            )
            for e in rows[:limit]
        ],
        nextCursor=rows[limit - 1].id if len(rows) > limit else None,
    )
