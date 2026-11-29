"""Bounded durable backfill with canonical checkpoints. Never signs or broadcasts."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.agreements.models import AgreementCandidate
from app.core.errors import APIError
from app.evidence.models import EvidenceBatch
from app.projects.models import Project
from app.reconciliation.events import EVENTS, decode_event
from app.reconciliation.models import ChainCheckpoint, ChainReorg, ChainSync
from app.settlement import chain
from app.settlement.models import ChainEvent, TransactionIntent


def block(rpc, height):
    value = rpc.rpc("eth_getBlockByNumber", [hex(height), False])
    if not value or int(value["number"], 16) != height:
        raise APIError(503, "INDEX_BLOCK_UNAVAILABLE", "The canonical block is unavailable.")
    if len(bytes.fromhex(value["hash"][2:])) != 32:
        raise ValueError("Invalid block hash")
    return value


def canonical_activation(db, candidate):
    rows = db.scalars(
        select(ChainEvent).where(
            ChainEvent.project_id == candidate.project_id,
            ChainEvent.event_name == "AgreementActivated",
            ChainEvent.orphaned.is_(False),
        )
    )
    project = db.get(Project, candidate.project_id)
    for row in rows:
        _, values = decode_event(project, {**row.decoded, "address": row.contract_address})
        if (
            values["version"] == int(candidate.version)
            and values["manifestHash"] == candidate.manifest_hash
            and values["termsRoot"] == candidate.terms_root
            and values["partiesHash"] == candidate.parties_hash
        ):
            return row
    return None


def canonical_anchor(db, project, batch):
    for row in db.scalars(
        select(ChainEvent).where(
            ChainEvent.project_id == project.id,
            ChainEvent.event_name == "EvidenceAnchored",
            ChainEvent.orphaned.is_(False),
        )
    ):
        _, values = decode_event(project, {**row.decoded, "address": row.contract_address})
        if (
            values["milestoneId"] == batch.milestone_id
            and values["root"] == batch.root
            and values["contributor"] == batch.contributor_wallet
        ):
            return row
    return None


def first_registry_block(rpc, project, target):
    """Binary search immutable deployed code; historical RPC is required, never skip on failure."""
    low, high = 0, target
    while low < high:
        middle = (low + high) // 2
        code = rpc.rpc("eth_getCode", [project.registry_address, hex(middle)])
        if not isinstance(code, str) or not code.startswith("0x"):
            raise ValueError("Invalid historical code")
        if code == "0x":
            low = middle + 1
        else:
            high = middle
    return low


def rewind(db, project, state, rpc):
    rows = db.scalars(
        select(ChainCheckpoint)
        .where(ChainCheckpoint.project_id == project.id, ChainCheckpoint.orphaned.is_(False))
        .order_by(ChainCheckpoint.height.desc())
    ).all()
    ancestor, digest = -1, None
    for row in rows:
        current = rpc.rpc("eth_getBlockByNumber", [hex(row.height), False])
        if current and current["hash"] == row.block_hash:
            ancestor, digest = row.height, row.block_hash
            break
    db.add(
        ChainReorg(
            project_id=project.id,
            previous_height=state.checkpoint_height,
            previous_hash=state.checkpoint_hash,
            ancestor_height=ancestor,
            ancestor_hash=digest,
        )
    )
    for row in rows:
        if row.height > ancestor:
            row.orphaned = True
    for event in db.scalars(
        select(ChainEvent).where(
            ChainEvent.project_id == project.id, ChainEvent.block_number > ancestor
        )
    ):
        event.orphaned = True
    for intent in db.scalars(
        select(TransactionIntent).where(
            TransactionIntent.project_id == project.id, TransactionIntent.confirmed_block > ancestor
        )
    ):
        intent.status = "REORGED"
    for batch in db.scalars(
        select(EvidenceBatch).where(
            EvidenceBatch.project_id == project.id, EvidenceBatch.confirmed_block > ancestor
        )
    ):
        batch.status = "REORGED"
    state.next_block = ancestor + 1
    state.checkpoint_height = ancestor if ancestor >= 0 else None
    state.checkpoint_hash = digest
    state.reorg_count += 1
    state.status = "REORGED"
    db.flush()


def observe(db, project, log, rpc, start, end):
    height = int(log["blockNumber"], 16)
    if not start <= height <= end:
        raise ValueError("Out-of-range log")
    name, values = decode_event(project, log)
    canonical = block(rpc, height)
    receipt = rpc.rpc("eth_getTransactionReceipt", [log["transactionHash"]])
    if (
        canonical["hash"] != log["blockHash"]
        or not receipt
        or receipt["status"] != "0x1"
        or receipt["transactionHash"] != log["transactionHash"]
        or receipt["blockHash"] != log["blockHash"]
        or int(receipt["blockNumber"], 16) != height
    ):
        raise APIError(503, "INDEX_RECEIPT_MISMATCH", "Indexed receipt is not canonical.")
    fields = [
        "address",
        "topics",
        "data",
        "transactionHash",
        "blockHash",
        "blockNumber",
        "logIndex",
    ]
    if not any(
        all(item.get(k) == log.get(k) for k in fields) and not item.get("removed", False)
        for item in receipt["logs"]
    ):
        raise APIError(503, "INDEX_LOG_MISMATCH", "Log is absent from its canonical receipt.")
    index = int(log["logIndex"], 16)
    if index < 0:
        raise ValueError("Negative log index")
    rows = db.scalars(
        select(ChainEvent).where(
            ChainEvent.chain_id == project.chain_id,
            ChainEvent.tx_hash == log["transactionHash"],
            ChainEvent.log_index == index,
        )
    ).all()
    existing = None
    raw = {"topics": log["topics"], "data": log["data"]}
    for row in rows:
        if row.block_hash == log["blockHash"]:
            if (
                row.project_id != project.id
                or row.contract_address != log["address"].lower()
                or row.block_number != height
                or row.decoded != raw
                or row.event_name != name
            ):
                raise ValueError("Contradictory immutable log")
            existing = row
        else:
            row.orphaned = True
    db.flush()
    if existing:
        existing.orphaned = False
    else:
        db.add(
            ChainEvent(
                project_id=project.id,
                chain_id=project.chain_id,
                contract_address=log["address"].lower(),
                tx_hash=log["transactionHash"],
                log_index=index,
                block_number=height,
                block_hash=log["blockHash"],
                event_name=name,
                decoded=raw,
                orphaned=False,
            )
        )
    db.flush()
    return name, values


def project_agreements(db, project, state, rpc):
    snapshot = rpc.snapshot(project, confirmed=True, at_block=state.checkpoint_height)
    version = snapshot["version"]
    state.canonical_version = version
    candidates = db.scalars(
        select(AgreementCandidate).where(AgreementCandidate.project_id == project.id)
    ).all()
    canonical = []
    for candidate in candidates:
        event = canonical_activation(db, candidate)
        if event and int(candidate.version) <= version:
            canonical.append((candidate, event))
        elif candidate.confirmed_tx:
            candidate.status = "STALE"
        elif candidate.status in {"SIGNING", "SUBMITTED"} and int(candidate.version) <= version:
            candidate.status = "STALE"
    db.flush()  # release partial-unique projection slots before restoring canonical rows
    for candidate, event in canonical:
        if not candidate.confirmed_tx:
            candidate.confirmed_tx, candidate.confirmed_block = event.tx_hash, event.block_number
            candidate.confirmed_block_hash = event.block_hash
        candidate.status = "ACTIVE" if int(candidate.version) == version else "SUPERSEDED"
    known = {int(candidate.version) for candidate, _ in canonical}
    if version > 10000:
        raise ValueError("Version reconciliation quota")
    state.missing_manifests = [str(v) for v in range(1, version + 1) if v not in known]
    # Only this explicit canonical recovery window permits projection regression in PostgreSQL.
    state.status = "REORGED"
    db.flush()
    project.active_version = version
    # Once activated, role/namespace locks persist even if the canonical chain is temporarily empty.
    if version:
        project.status = "ACTIVE"
    db.flush()
    from app.work_items.policy import activated_proposals

    active = next((c for c, _ in canonical if int(c.version) == version), None)
    if active:
        activated_proposals(db, active, version)


def reconcile_transactions(db, project, rpc):
    from app.settlement.service import confirm_intent

    rows = db.scalars(
        select(TransactionIntent)
        .where(TransactionIntent.project_id == project.id, TransactionIntent.tx_hash.is_not(None))
        .order_by(TransactionIntent.created_at.desc())
        .limit(100)
    )
    for intent in rows:
        with db.begin_nested():
            confirm_intent(db, project, intent, intent.tx_hash, rpc)
    for batch in db.scalars(select(EvidenceBatch).where(EvidenceBatch.project_id == project.id)):
        event = canonical_anchor(db, project, batch)
        if event:
            if not batch.confirmed_tx:
                batch.confirmed_tx, batch.confirmed_block = event.tx_hash, event.block_number
                batch.confirmed_block_hash = event.block_hash
            batch.status = "CONFIRMED"
        elif batch.confirmed_tx:
            batch.status = "REORGED"


def sync_project(db, project, rpc, span=500):
    head = rpc.head()
    target = int(head["number"], 16) - rpc.settings.confirmations + 1
    if target < 0:
        raise ValueError("Insufficient chain history")
    chain.deployment(rpc, project, hex(target))
    state = db.get(ChainSync, project.id)
    if state is None:
        state = ChainSync(
            project_id=project.id, next_block=first_registry_block(rpc, project, target)
        )
        db.add(state)
        db.flush()
    state.target_height, state.error_code, state.retry_after = target, None, None
    if state.checkpoint_height is not None:
        current = rpc.rpc("eth_getBlockByNumber", [hex(state.checkpoint_height), False])
        if not current or current["hash"] != state.checkpoint_hash:
            rewind(db, project, state, rpc)
    if target < state.next_block:
        if state.checkpoint_height == target:
            project_agreements(db, project, state, rpc)
            reconcile_transactions(db, project, rpc)
            state.status = "NEEDS_MANIFEST" if state.missing_manifests else "CURRENT"
        state.updated_at = datetime.now(UTC)
        return state
    start, end = state.next_block, min(target, state.next_block + span - 1)
    end_block = block(rpc, end)
    if state.checkpoint_height is not None and start == state.checkpoint_height + 1:
        if block(rpc, start)["parentHash"] != state.checkpoint_hash:
            raise APIError(503, "INDEX_FORK_CHANGED", "The fork changed during synchronization.")
    logs = rpc.rpc(
        "eth_getLogs",
        [
            {
                "fromBlock": hex(start),
                "toBlock": hex(end),
                "address": [
                    project.registry_address,
                    project.evidence_address,
                    project.escrow_address,
                ],
                "topics": [list(EVENTS), project.chain_project_id],
            }
        ],
    )
    if not isinstance(logs, list) or len(logs) > 1000:
        raise ValueError("Log batch quota")
    for log in sorted(logs, key=lambda v: (int(v["blockNumber"], 16), int(v["logIndex"], 16))):
        observe(db, project, log, rpc, start, end)
    if block(rpc, end)["hash"] != end_block["hash"]:
        raise APIError(503, "INDEX_FORK_CHANGED", "The fork changed during synchronization.")
    checkpoint = db.scalar(
        select(ChainCheckpoint).where(
            ChainCheckpoint.project_id == project.id,
            ChainCheckpoint.height == end,
            ChainCheckpoint.block_hash == end_block["hash"],
        )
    )
    if checkpoint:
        checkpoint.orphaned = False
    else:
        db.add(ChainCheckpoint(project_id=project.id, height=end, block_hash=end_block["hash"]))
    state.next_block, state.checkpoint_height, state.checkpoint_hash = (
        end + 1,
        end,
        end_block["hash"],
    )
    if end == target:
        project_agreements(db, project, state, rpc)
        # Independent live state verifies funding/tranche accounting even for external transactions.
        chain.settlement_snapshot(rpc, project)
        reconcile_transactions(db, project, rpc)
        state.status = "NEEDS_MANIFEST" if state.missing_manifests else "CURRENT"
    else:
        state.status = "SYNCING"
    state.updated_at = datetime.now(UTC)
    return state


def process_one(engine, rpc):
    """Project-first locking; checkpoint and verified facts commit together."""
    with Session(engine) as db, db.begin():
        project = db.scalar(
            select(Project)
            .outerjoin(ChainSync)
            .where(
                Project.chain_id == rpc.settings.chain_id,
                Project.chain_project_id.is_not(None),
                Project.registry_code_hash.is_not(None),
                Project.evidence_code_hash.is_not(None),
                Project.escrow_code_hash.is_not(None),
                or_(ChainSync.retry_after.is_(None), ChainSync.retry_after <= datetime.now(UTC)),
            )
            .order_by(ChainSync.updated_at.asc().nullsfirst(), Project.id)
            .with_for_update(of=Project, skip_locked=True)
            .limit(1)
        )
        if project is None:
            return False
        try:
            with db.begin_nested():
                sync_project(db, project, rpc)
        except Exception as error:
            state = db.get(ChainSync, project.id)
            if state is None:
                state = ChainSync(project_id=project.id)
                db.add(state)
            state.status = "UNAVAILABLE"
            state.error_code = (
                error.code if isinstance(error, APIError) else "INVALID_CHAIN_RESPONSE"
            )
            state.updated_at = datetime.now(UTC)
            state.retry_after = datetime.now(UTC) + timedelta(seconds=30)
        return True
