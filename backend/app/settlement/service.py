from datetime import UTC, datetime, timedelta
from uuid import UUID

from eth_hash.auto import keccak
from sqlalchemy import select

from app.agreements.chain import verified_response
from app.agreements.models import AgreementCandidate, AgreementTerm
from app.agreements.service import current_snapshot
from app.core.errors import APIError, conflict, missing
from app.evidence.models import EvidenceBatch
from app.projects.access import require_wallet
from app.projects.models import ProjectParty
from app.protocol.hashing import canonical_bytes
from app.settlement import broadcasts, chain
from app.settlement.models import ChainEvent, TransactionBroadcast, TransactionIntent


def intent_view(db, row):
    return {
        "id": row.id,
        "action": row.action,
        "status": row.status,
        "txHash": row.tx_hash,
        "expiresAt": row.expires_at.astimezone(UTC).isoformat(),
        "transaction": row.transaction,
        "broadcasts": [
            {"txHash": item.tx_hash, "nonce": item.nonce, "replacesHash": item.replaces_hash}
            for item in db.scalars(
                select(TransactionBroadcast)
                .where(TransactionBroadcast.intent_id == row.id)
                .order_by(TransactionBroadcast.position)
            )
        ],
    }


def actor_party(db, project, identity):
    party = db.get(ProjectParty, (project.id, identity.user.id))
    if not party:
        raise APIError(403, "FIXED_PARTY_REQUIRED", "A fixed project participant is required.")
    require_wallet(db, identity.user.id, project.chain_id, party.wallet_address)
    return party


def terms_tuple(term):
    v = term.encoded_terms
    return [
        chain.identifier(v[0]),
        int(v[1]),
        chain.identifier(v[2]),
        v[3],
        *[int(n) for n in v[4:9]],
        v[9],
        [int(n) for n in v[10]],
        [int(n) for n in v[11]],
    ]


def transaction(db, project, payload, identity, rpc):
    party = actor_party(db, project, identity)
    rpc.require_eoa(party.wallet_address)
    head = rpc.head()
    chain.deployment(rpc, project, hex(int(head["number"], 16)))
    action = payload.action
    target = project.escrow_address
    summary = {"action": action, "projectId": project.chain_project_id}
    mid = payload.milestoneId
    if mid:
        summary["milestoneId"] = mid
    if payload.payee:
        summary["payee"] = payload.payee
    if action in {"APPROVE_TOKEN", "FUND"}:
        if party.role != "CLIENT":
            raise APIError(403, "CLIENT_REQUIRED", "Only the fixed client can approve/fund.")
        snapshot = current_snapshot(rpc, project)
        candidate = db.scalar(
            select(AgreementCandidate).where(
                AgreementCandidate.project_id == project.id,
                AgreementCandidate.version == snapshot["version"],
                AgreementCandidate.status.in_(["ACTIVE", "SUPERSEDED"]),
            )
        )
        if candidate is None or candidate.manifest_hash != snapshot["manifestHash"]:
            raise conflict("Import/reconcile the current active agreement before funding.")
        term = db.get(AgreementTerm, (candidate.id, mid))
        if term is None:
            raise missing()
        summary.update(
            {
                "version": str(int(candidate.version)),
                "amountUnits": str(term.encoded_terms[4]),
                "termsHash": term.leaf_hash,
                "manifestHash": candidate.manifest_hash,
            }
        )
        if action == "APPROVE_TOKEN":
            target = project.token_address
            data = chain.calldata(
                "approve(address,uint256)",
                ["address", "uint256"],
                [project.escrow_address, int(term.encoded_terms[4])],
            )
        else:
            data = chain.calldata(
                "fund(" + chain.TERMS_TYPE + ",bytes32[])",
                [chain.TERMS_TYPE, "bytes32[]"],
                [terms_tuple(term), [chain.identifier(p) for p in term.proof]],
            )
    elif action == "ANCHOR":
        batch = db.get(EvidenceBatch, payload.batchId)
        if not batch or batch.project_id != project.id:
            raise missing()
        if batch.contributor_wallet != party.wallet_address or party.role != "CONTRIBUTOR":
            raise APIError(403, "CONTRIBUTOR_REQUIRED", "Self-anchor your own contributor batch.")
        args = [
            chain.identifier(project.chain_project_id),
            chain.identifier(batch.milestone_id),
            batch.contributor_wallet,
            chain.identifier(batch.root),
        ]
        types = ["bytes32", "bytes32", "address", "bytes32"]
        if chain.scalar(
            rpc,
            project.evidence_address,
            "isAnchored(bytes32,bytes32,address,bytes32)",
            types,
            args,
            "bool",
        ):
            raise conflict("This root is already anchored; confirm/export its original receipt.")
        target = project.evidence_address
        data = chain.calldata("anchor(bytes32,bytes32,address,bytes32)", types, args)
        summary.update(
            {
                "batchId": str(batch.id),
                "milestoneId": batch.milestone_id,
                "payee": batch.contributor_wallet,
                "root": batch.root,
            }
        )
    else:
        args = [chain.identifier(project.chain_project_id), chain.identifier(mid)]
        types = ["bytes32", "bytes32"]
        if action == "SUBMIT":
            if party.role != "CONTRIBUTOR":
                raise APIError(403, "CONTRIBUTOR_REQUIRED", "Only the fixed payee submits.")
            signature = "submit(bytes32,bytes32,bytes32)"
            types += ["bytes32"]
            args += [chain.identifier(payload.root)]
            summary.update({"payee": party.wallet_address, "root": payload.root})
        else:
            types += ["address"]
            args += [payload.payee]
            if action == "ACCEPT":
                if party.role != "CLIENT":
                    raise APIError(403, "CLIENT_REQUIRED", "Only the fixed client accepts.")
                signature = "accept(bytes32,bytes32,address)"
            elif action == "DISPUTE":
                if party.role != "CLIENT" and party.wallet_address != payload.payee:
                    raise APIError(
                        403,
                        "DISPUTE_PARTY_REQUIRED",
                        "Only client or this payee can dispute the tranche.",
                    )
                signature = "openDispute(bytes32,bytes32,address,bytes32)"
                types += ["bytes32"]
                args += [chain.identifier(payload.reasonHash)]
                summary["reasonHash"] = payload.reasonHash
            elif action == "RESOLVE":
                if party.role != "RESOLVER":
                    raise APIError(403, "RESOLVER_REQUIRED", "Only the fixed resolver can decide.")
                signature = "resolve(bytes32,bytes32,address,uint256,bytes32)"
                types += ["uint256", "bytes32"]
                args += [int(payload.awardPayeeUnits), chain.identifier(payload.decisionHash)]
                summary.update(
                    {
                        "awardPayeeUnits": payload.awardPayeeUnits,
                        "decisionHash": payload.decisionHash,
                    }
                )
            else:
                signature = (
                    "claim(bytes32,bytes32,address)"
                    if action == "CLAIM"
                    else "applyTimeout(bytes32,bytes32,address)"
                )
        data = chain.calldata(signature, types, args)
    tx = {"from": party.wallet_address, "to": target, "data": data, "value": "0x0"}
    rpc.rpc("eth_call", [tx, "latest"])
    gas = int(rpc.rpc("eth_estimateGas", [tx]), 16)
    return {
        "chainId": project.chain_id,
        "to": target,
        "data": data,
        "value": "0",
        "expectedFrom": party.wallet_address,
        "gasEstimate": str(gas),
        "summary": summary,
    }


def create_intent(db, project, payload, identity, rpc, key):
    if (
        key is None
        or not 16 <= len(key) <= 128
        or not key.isascii()
        or any(not 33 <= ord(c) <= 126 for c in key)
    ):
        raise APIError(
            422, "IDEMPOTENCY_KEY_REQUIRED", "Use a printable 16–128 character Idempotency-Key."
        )
    request = payload.model_dump(mode="json", exclude_none=True)
    digest = (
        "0x" + keccak(canonical_bytes({"projectId": str(project.id), "request": request})).hex()
    )
    old = db.scalar(
        select(TransactionIntent)
        .where(
            TransactionIntent.actor_id == identity.user.id,
            TransactionIntent.action == payload.action,
            TransactionIntent.idempotency_key == key,
        )
        .with_for_update()
    )
    if old:
        if old.payload_hash != digest:
            raise conflict("Idempotency key was reused for a different request.")
        if old.expires_at <= datetime.now(UTC) and old.status == "PREPARED":
            raise conflict("This unsigned intent expired; prepare with a fresh key.")
        return old
    tx = transaction(db, project, payload, identity, rpc)
    row = TransactionIntent(
        project_id=project.id,
        actor_id=identity.user.id,
        action=payload.action,
        idempotency_key=key,
        payload_hash=digest,
        request=request,
        transaction=tx,
        expires_at=datetime.now(UTC) + timedelta(minutes=5),
    )
    db.add(row)
    db.flush()
    return row


def event_for_action(result, project, row):
    summary = row.transaction["summary"]
    action = row.action
    mid = summary.get("milestoneId")
    payee = summary.get("payee")
    topics = [project.chain_project_id, mid]
    if action == "APPROVE_TOKEN":
        values, log = chain.matching_log(
            result,
            project.token_address,
            "Approval(address,address,uint256)",
            [
                chain.address_topic(row.transaction["expectedFrom"]),
                chain.address_topic(project.escrow_address),
            ],
            ["uint256"],
        )
        if values[0] != int(summary["amountUnits"]):
            raise conflict("Approval amount does not match the exact intent.")
        return "Approval", log
    if action == "FUND":
        values, log = chain.matching_log(
            result,
            project.escrow_address,
            "MilestoneFunded(bytes32,bytes32,address,uint256,bytes32,uint256)",
            [*topics, chain.address_topic(row.transaction["expectedFrom"])],
            ["uint256", "bytes32", "uint256"],
        )
        if (
            values[0] != int(summary["version"])
            or "0x" + values[1].hex() != summary["termsHash"]
            or values[2] != int(summary["amountUnits"])
        ):
            raise conflict("Funding event does not match the pinned terms.")
        m = chain.milestone(result["rpc"], project, mid, result["confirmedTag"])
        if (
            not m
            or m["termsHash"] != summary["termsHash"]
            or m["version"] != summary["version"]
            or m["budget"] != summary["amountUnits"]
            or m["client"] != row.transaction["expectedFrom"]
        ):
            raise conflict("Funded state did not match the commitment.")
        return "MilestoneFunded", log
    signatures = {
        "SUBMIT": (
            "EvidenceSubmitted(bytes32,bytes32,address,bytes32,uint256)",
            ["bytes32", "uint256"],
        ),
        "ACCEPT": ("TrancheAccepted(bytes32,bytes32,address,uint256,bool)", ["uint256", "bool"]),
        "DISPUTE": (
            "DisputeOpened(bytes32,bytes32,address,address,bytes32,uint256)",
            ["address", "bytes32", "uint256"],
        ),
        "RESOLVE": (
            "DisputeResolved(bytes32,bytes32,address,uint256,bool,bytes32)",
            ["uint256", "bool", "bytes32"],
        ),
        "CLAIM": (
            "TrancheSettled(bytes32,bytes32,address,uint256,uint256)",
            ["uint256", "uint256"],
        ),
    }
    if action == "TIMEOUT":
        for name, outputs in [
            ("TrancheAccepted(bytes32,bytes32,address,uint256,bool)", ["uint256", "bool"]),
            (
                "DisputeResolved(bytes32,bytes32,address,uint256,bool,bytes32)",
                ["uint256", "bool", "bytes32"],
            ),
            ("TrancheRefunded(bytes32,bytes32,address,uint256)", ["uint256"]),
        ]:
            try:
                values, log = chain.matching_log(
                    result,
                    project.escrow_address,
                    name,
                    [*topics, chain.address_topic(payee)],
                    outputs,
                )
                t = chain.tranche(result["rpc"], project, mid, payee, result["confirmedTag"])
                if name.startswith("TrancheAccepted"):
                    valid = values[1] is True and values[0] == int(t["acceptedAt"])
                elif name.startswith("DisputeResolved"):
                    valid = (
                        values[1] is True
                        and t["fallbackResolution"] is True
                        and values[0] == int(t["awardPayee"])
                        and "0x" + values[2].hex() == t["decisionHash"]
                    )
                else:
                    valid = t["state"] == "REFUNDED" and values[0] == int(t["refunded"]) == int(
                        t["amount"]
                    )
                if not valid:
                    raise conflict("The timeout event does not match confirmed tranche state.")
                return name.split("(")[0], log
            except APIError as error:
                if error.code != "EVENT_MISMATCH":
                    raise
        raise conflict("Timeout event is missing.")
    signature, outputs = signatures[action]
    values, log = chain.matching_log(
        result, project.escrow_address, signature, [*topics, chain.address_topic(payee)], outputs
    )
    if action == "SUBMIT" and "0x" + values[0].hex() != summary["root"]:
        raise conflict("Submission root does not match.")
    if action == "DISPUTE" and "0x" + values[1].hex() != summary["reasonHash"]:
        raise conflict("Dispute reason does not match.")
    if action == "RESOLVE" and (
        values[0] != int(summary["awardPayeeUnits"])
        or values[1]
        or "0x" + values[2].hex() != summary["decisionHash"]
    ):
        raise conflict("Resolver award/document does not match.")
    t = chain.tranche(result["rpc"], project, mid, payee, result["confirmedTag"])
    if action == "SUBMIT":
        valid = t["submissionRoot"] == summary["root"] and int(t["submittedAt"]) == values[1]
    elif action == "ACCEPT":
        valid = values[1] is False and int(t["acceptedAt"]) == values[0]
    elif action == "DISPUTE":
        valid = (
            t["reasonHash"] == summary["reasonHash"]
            and int(t["disputedAt"]) == values[2]
            and values[0].lower() == row.transaction["expectedFrom"]
        )
    elif action == "RESOLVE":
        valid = (
            int(t["awardPayee"]) == values[0]
            and t["decisionHash"] == summary["decisionHash"]
            and t["fallbackResolution"] is False
        )
    else:
        valid = (
            t["state"] in {"SETTLED", "REFUNDED"}
            and int(t["paid"]) == values[0]
            and int(t["refunded"]) == values[1]
            and values[0] + values[1] == int(t["amount"])
        )
    if not valid:
        raise conflict("The receipt event does not match confirmed immutable tranche facts.")
    return signature.split("(")[0], log


@verified_response
def confirm_intent(db, project, row, tx_hash, rpc):
    if row.tx_hash and row.tx_hash != tx_hash:
        raise conflict("This intent is already bound to another transaction.")
    if row.confirmed_block is not None:
        canonical = rpc.rpc("eth_getBlockByNumber", [hex(row.confirmed_block), False])
        if not canonical or canonical["hash"] != row.confirmed_block_hash:
            row.status = "REORGED"
            for event in db.scalars(
                select(ChainEvent).where(
                    ChainEvent.chain_id == project.chain_id, ChainEvent.tx_hash == tx_hash
                )
            ):
                event.orphaned = True
    tx = rpc.rpc("eth_getTransactionByHash", [tx_hash])
    if tx is None:
        if row.status != "REORGED":
            row.status = "UNKNOWN"
        return row.status
    expected = row.transaction
    broadcasts.verify_transaction(project, row, tx, tx_hash)
    broadcasts.record(db, row, tx, tx_hash)
    try:
        result = chain.receipt(rpc, project, tx_hash, expected["to"])
    except APIError as error:
        if error.code not in {"CHAIN_REORG", "TRANSACTION_REVERTED"}:
            raise
        row.status = "REORGED" if error.code == "CHAIN_REORG" else "REVERTED"
        row.tx_hash = tx_hash
        if row.status == "REORGED":
            for event in db.scalars(
                select(ChainEvent).where(
                    ChainEvent.chain_id == project.chain_id, ChainEvent.tx_hash == tx_hash
                )
            ):
                event.orphaned = True
        return row.status
    row.tx_hash = tx_hash
    if result is None:
        row.status = "PENDING"
        return row.status
    result["rpc"] = rpc
    if row.action == "ANCHOR":
        batch = db.get(EvidenceBatch, UUID(row.request["batchId"]))
        anchored = chain.confirm_anchor(rpc, project, batch, tx_hash)
        if anchored is None:
            row.status = "PENDING"
            return row.status
        name, log = "EvidenceAnchored", anchored["event"]
        if batch.confirmed_tx and batch.confirmed_tx != tx_hash:
            raise conflict("Batch already has a confirmed anchor.")
        batch.status = "CONFIRMED"
        batch.confirmed_tx = tx_hash
        batch.confirmed_block = result["blockNumber"]
        batch.confirmed_block_hash = result["blockHash"]
    else:
        name, log = event_for_action(result, project, row)
    existing = db.scalar(
        select(ChainEvent).where(
            ChainEvent.chain_id == project.chain_id,
            ChainEvent.tx_hash == tx_hash,
            ChainEvent.log_index == int(log["logIndex"], 16),
            ChainEvent.block_hash == result["blockHash"],
        )
    )
    for old in db.scalars(
        select(ChainEvent).where(
            ChainEvent.chain_id == project.chain_id,
            ChainEvent.tx_hash == tx_hash,
            ChainEvent.log_index == int(log["logIndex"], 16),
            ChainEvent.block_hash != result["blockHash"],
        )
    ):
        old.orphaned = True
    db.flush()
    if existing is None:
        db.add(
            ChainEvent(
                project_id=project.id,
                chain_id=project.chain_id,
                contract_address=expected["to"],
                tx_hash=tx_hash,
                log_index=int(log["logIndex"], 16),
                block_number=result["blockNumber"],
                block_hash=result["blockHash"],
                event_name=name,
                decoded={"topics": log["topics"], "data": log["data"]},
            )
        )
    else:
        existing.orphaned = False
    row.status = "CONFIRMED"
    row.confirmed_block = result["blockNumber"]
    row.confirmed_block_hash = result["blockHash"]
    return row.status


def refresh_intent(db, project, row, rpc):
    if row.tx_hash:
        return confirm_intent(db, project, row, row.tx_hash, rpc)
    if row.expires_at <= datetime.now(UTC):
        row.status = "EXPIRED"
    return row.status


@verified_response
def recover_replacement(db, project, row, tx_hash, rpc):
    """Attach an already-public same-nonce speed-up, never authorize new execution."""
    if row.tx_hash == tx_hash:
        return confirm_intent(db, project, row, tx_hash, rpc)
    if (
        not row.tx_hash
        or row.status not in {"PENDING", "UNKNOWN"}
        or row.confirmed_block is not None
    ):
        raise conflict("Only an unconfirmed broadcast can have a replacement recovered.")
    if db.get(TransactionBroadcast, (row.id, tx_hash)) is not None:
        raise conflict("A superseded hash cannot be selected again.")
    head = rpc.head()
    chain.deployment(rpc, project, hex(int(head["number"], 16)))
    old_hash = row.tx_hash
    if rpc.rpc("eth_getTransactionReceipt", [old_hash]) is not None:
        raise conflict("The current transaction is already mined; reconcile its receipt first.")
    old = db.get(TransactionBroadcast, (row.id, old_hash))
    prior_tx = rpc.rpc("eth_getTransactionByHash", [old_hash])
    if prior_tx is not None:
        broadcasts.verify_transaction(project, row, prior_tx, old_hash, strict_chain=True)
        if prior_tx.get("blockNumber") is not None or prior_tx.get("blockHash") is not None:
            raise conflict("The current transaction is already mined; reconcile its receipt first.")
        old = broadcasts.record(db, row, prior_tx, old_hash)
    if old is None:
        raise conflict("The original nonce is unavailable; replacement cannot be verified.")
    tx = rpc.rpc("eth_getTransactionByHash", [tx_hash])
    if tx is None:
        raise conflict("The replacement is not visible on the configured chain yet.")
    broadcasts.verify_transaction(project, row, tx, tx_hash, strict_chain=True)
    if broadcasts.nonce(tx) != old.nonce:
        raise conflict("The replacement must use the original sender nonce.")
    broadcasts.record(db, row, tx, tx_hash, replaces=old_hash)
    row.tx_hash = tx_hash
    # Canonical receipt/event/state checks are identical to original confirmation.
    return confirm_intent(db, project, row, tx_hash, rpc)
