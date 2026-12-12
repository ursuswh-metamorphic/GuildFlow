"""Versioned local journal seals. No wallet material or financial authorization."""

import hashlib
import hmac
import json
import sqlite3
from uuid import uuid4

VERSION = 1
APPLICATION_ID = 0x47464A31
TABLES = ("journal_identity", "mandates", "revocations", "executions", "events", "recoveries")
MAX_ROWS = 100_000


class JournalFault(RuntimeError):
    """Only fixed non-sensitive diagnostic codes cross this boundary."""


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def authenticate(value, key):
    data = b"GuildFlow/JournalSeal/v1\n" + canonical(value)
    # Fixture-only seals are checksums, never represented as authenticated custody.
    return (
        hmac.new(key, data, hashlib.sha256).hexdigest() if key else hashlib.sha256(data).hexdigest()
    )


def state(db, limits=None):
    roots, counts = {}, {}
    for table in TABLES:
        count = db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        if count > MAX_ROWS:
            raise JournalFault("JOURNAL_RESOURCE_LIMIT")
        limit = count if limits is None else limits[table]
        if type(limit) is not int or not 0 <= limit <= count:
            raise JournalFault("JOURNAL_HISTORY_GAP")
        rows = [
            dict(row)
            for row in db.execute(f"SELECT * FROM {table} ORDER BY rowid LIMIT ?", (limit,))
        ]
        roots[table], counts[table] = digest(rows), limit
    return digest(roots), counts


def initialize(db, environment):
    db.executescript(f"""
        PRAGMA application_id={APPLICATION_ID};
        PRAGMA user_version={VERSION};
        CREATE TABLE journal_identity (
            id TEXT PRIMARY KEY, environment TEXT NOT NULL, schema_version INTEGER NOT NULL);
        CREATE TABLE recoveries (
            id TEXT PRIMARY KEY, source_root TEXT NOT NULL, mode TEXT NOT NULL
            CHECK(mode='READBACK_ONLY'));
        CREATE TABLE integrity_seals (
            sequence INTEGER PRIMARY KEY AUTOINCREMENT, previous_hash TEXT NOT NULL,
            state_hash TEXT NOT NULL, counts TEXT NOT NULL,
            digest TEXT NOT NULL, mac TEXT NOT NULL);
    """)
    db.execute("INSERT INTO journal_identity VALUES(?,?,?)", (str(uuid4()), environment, VERSION))


def seal(db, key):
    previous = db.execute("SELECT * FROM integrity_seals ORDER BY sequence DESC LIMIT 1").fetchone()
    root, counts = state(db)
    value = {
        "sequence": previous["sequence"] + 1 if previous else 1,
        "previous": previous["digest"] if previous else "0" * 64,
        "state": root,
        "counts": counts,
    }
    fingerprint = digest(value)
    db.execute(
        "INSERT INTO integrity_seals VALUES(?,?,?,?,?,?)",
        (
            value["sequence"],
            value["previous"],
            root,
            canonical(counts).decode(),
            fingerprint,
            authenticate(value, key),
        ),
    )
    return fingerprint


def verify(db, key, environment):
    owns_transaction = not db.in_transaction
    if owns_transaction:
        db.execute("BEGIN")
    try:
        return _verify(db, key, environment)
    finally:
        if owns_transaction:
            db.execute("ROLLBACK")


def _verify(db, key, environment):
    try:
        if (
            db.execute("PRAGMA application_id").fetchone()[0] != APPLICATION_ID
            or db.execute("PRAGMA user_version").fetchone()[0] != VERSION
        ):
            raise JournalFault("JOURNAL_SCHEMA_UNSUPPORTED")
        if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise JournalFault("JOURNAL_CORRUPT")
        identity = db.execute("SELECT * FROM journal_identity").fetchall()
        if len(identity) != 1 or identity[0]["environment"] != environment:
            raise JournalFault("JOURNAL_ENVIRONMENT_MISMATCH")
        if identity[0]["schema_version"] != VERSION:
            raise JournalFault("JOURNAL_SCHEMA_UNSUPPORTED")
        observations = db.execute("SELECT * FROM integrity_seals ORDER BY sequence").fetchall()
        if not observations or len(observations) > MAX_ROWS:
            raise JournalFault("JOURNAL_HISTORY_GAP")
        previous = "0" * 64
        for number, row in enumerate(observations, 1):
            value = {
                "sequence": number,
                "previous": previous,
                "state": row["state_hash"],
                "counts": json.loads(row["counts"]),
            }
            if (
                row["sequence"] != number
                or row["previous_hash"] != previous
                or row["digest"] != digest(value)
                or not hmac.compare_digest(row["mac"], authenticate(value, key))
            ):
                raise JournalFault("JOURNAL_INTEGRITY_FAILED")
            previous = row["digest"]
        root, counts = state(db)
        if root != observations[-1]["state_hash"] or counts != json.loads(
            observations[-1]["counts"]
        ):
            raise JournalFault("JOURNAL_INTEGRITY_FAILED")
        return {
            "journalId": identity[0]["id"],
            "environment": environment,
            "schemaVersion": VERSION,
            "root": previous,
            "stateHash": root,
            "counts": counts,
            "authenticated": key is not None,
            "readbackOnly": bool(counts["recoveries"]),
        }
    except (sqlite3.DatabaseError, ValueError, TypeError, KeyError):
        raise JournalFault("JOURNAL_CORRUPT") from None
