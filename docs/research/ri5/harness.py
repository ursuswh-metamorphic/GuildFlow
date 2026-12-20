"""Bounded synthetic experiment runner. Failed or interrupted calls consume budget."""

import hashlib
import json
import sqlite3
import time
from contextlib import closing
from typing import Protocol

from jsonschema import Draft202012Validator


class Provider(Protocol):
    def generate(self, spec: dict) -> tuple[str, dict]: ...


def key(spec):
    return hashlib.sha256(
        json.dumps(spec, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def execute(provider: Provider, db, spec, limit, pause=0, sleep=time.sleep):
    validator = Draft202012Validator(spec["schema"])
    digest = key(spec)
    with closing(sqlite3.connect(db, isolation_level=None)) as con:
        con.execute(
            "CREATE TABLE IF NOT EXISTS calls(k TEXT, start REAL, status TEXT, ms REAL, raw TEXT, usage TEXT)"
        )
        for attempt in range(3):
            con.execute("BEGIN IMMEDIATE")
            row = con.execute(
                "SELECT status,raw,usage FROM calls WHERE k=? ORDER BY rowid DESC LIMIT 1",
                (digest,),
            ).fetchone()
            if row and row[0] == "ok":
                return json.loads(row[1]), json.loads(row[2])
            if row and (attempt == 0 or row[0] != "transient"):
                raise RuntimeError("previous failure or uncertain dispatch")
            # A different prompt must not sidestep a provider stop or uncertain retry.
            blocked = con.execute(
                "SELECT 1 FROM calls WHERE k<>? AND status<>'ok' AND rowid IN "
                "(SELECT max(rowid) FROM calls GROUP BY k) LIMIT 1",
                (digest,),
            ).fetchone()
            if blocked:
                raise RuntimeError("journal requires reconciliation")
            count, last, pending = con.execute(
                "SELECT count(*),max(start),sum(status='pending') FROM calls"
            ).fetchone()
            if count >= limit or pending:
                raise RuntimeError("budget exhausted or unfinished dispatch")
            if last and time.time() - last < pause:
                raise RuntimeError("cooldown")
            ident = con.execute(
                "INSERT INTO calls(k,start,status) VALUES(?,?,'pending')",
                (digest, time.time()),
            ).lastrowid
            con.commit()
            start = time.monotonic()
            raw = None
            usage = {}
            try:
                raw, usage = provider.generate(spec)
                parsed = json.loads(raw)
                validator.validate(parsed)
                status = "ok"
            except Exception as err:  # noqa: BLE001 - never persist provider messages
                code = getattr(err, "code", None)
                status = (
                    "transient"
                    if code in (500, 502, 503, 504)
                    else (
                        "http" + str(code)
                        if isinstance(code, int)
                        else "invalid_or_unavailable"
                    )
                )
            con.execute(
                "UPDATE calls SET status=?,ms=?,raw=?,usage=? WHERE rowid=?",
                (
                    status,
                    round((time.monotonic() - start) * 1000, 2),
                    raw,
                    json.dumps(usage),
                    ident,
                ),
            )
            if status == "ok":
                return parsed, usage
            if status != "transient" or attempt == 2:
                raise RuntimeError(status)
            sleep(max(pause, 2**attempt))
