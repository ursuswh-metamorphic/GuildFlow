"""Immutable public hash/nonce history; no signing, broadcasting or fee replacement."""

import re

from sqlalchemy import func, select

from app.core.errors import APIError, conflict
from app.settlement.models import TransactionBroadcast


def nonce(tx):
    value = tx.get("nonce")
    if value is None:
        return None
    if not isinstance(value, str) or not re.fullmatch(
        r"0x(?:0|[1-9a-fA-F][0-9a-fA-F]{0,15})", value
    ):
        raise APIError(
            503, "INVALID_CHAIN_RESPONSE", "The transaction nonce could not be verified."
        )
    return str(int(value, 16))


def verify_transaction(project, row, tx, tx_hash, strict_chain=False):
    expected = row.transaction
    if (
        tx.get("from", "").lower() != expected["expectedFrom"]
        or tx.get("to", "").lower() != expected["to"]
        or tx.get("input", "").lower() != expected["data"]
        or int(tx.get("value", "0x1"), 16) != 0
        or tx.get("hash", "").lower() != tx_hash
        or (strict_chain and tx.get("chainId") is None)
        or (tx.get("chainId") is not None and int(tx["chainId"], 16) != project.chain_id)
    ):
        raise conflict(
            "Broadcast transaction must match the exact chain/from/to/calldata/value intent."
        )


def record(db, row, tx, tx_hash, replaces=None):
    value = nonce(tx)
    old = db.get(TransactionBroadcast, (row.id, tx_hash))
    if old:
        if old.nonce != value:
            raise conflict("The observed transaction nonce changed.")
        return old
    if value is None:
        # Legacy RPC responses can still be confirmed by the existing exact
        # receipt path, but cannot authorize replacement without nonce evidence.
        return None
    count = db.scalar(
        select(func.count())
        .select_from(TransactionBroadcast)
        .where(TransactionBroadcast.intent_id == row.id)
    )
    if count >= 64:
        raise conflict("This intent has reached its broadcast-history limit.")
    observation = TransactionBroadcast(
        intent_id=row.id,
        tx_hash=tx_hash,
        nonce=value,
        position=count + 1,
        replaces_hash=replaces,
    )
    db.add(observation)
    db.flush()
    return observation
