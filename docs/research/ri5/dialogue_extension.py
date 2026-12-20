"""One supplemental block only if a transient error consumed one slot."""

import json
import sqlite3
import time
from contextlib import closing
from pathlib import Path

from dialogue import DB, LANGS, advance, inputs, request
from harness import execute, key

EXTRA = "private/endpoint-v1.sqlite"


def continuation(rows):
    if [r[1] for r in rows] != ["ok", "transient", "ok", "ok"]:
        raise ValueError("wrong history")
    live = {k: {} for k in LANGS}
    streams = inputs()
    b = 0
    for digest, status, raw, usage in rows:
        if key(request(streams, live, 8 * b)) != digest:
            raise ValueError("prior mismatch")
        if status == "transient" and raw is None:
            continue
        if usage["actual"] != "gemini-helium" or usage["finish"] != "FinishReason.STOP":
            raise ValueError("incomplete")
        advance(streams, live, b * 8, json.loads(raw)["rows"])
        b += 1
    return request(streams, live, 24)


def run():
    from gemini import Gemini, check_policy, client, discover, genai

    with closing(sqlite3.connect(f"file:{DB}?mode=ro", uri=True)) as con:
        slots = con.execute(
            "select k,status,raw,usage,start from calls order by rowid"
        ).fetchall()
    spec = continuation([(k, s, r, json.loads(u)) for k, s, r, u, _ in slots])
    if genai.__version__ != spec["sdk"]:
        raise ValueError("sdk")
    time.sleep(max(0, 66 + slots[-1][-1] - time.time()))
    with client() as c:
        policy = json.loads(Path("private/free.json").read_bytes())
        if check_policy(policy, discover(c)) != spec["model"]:
            raise ValueError("provider")
        _, usage = execute(Gemini(c), EXTRA, spec, 1, pause=65)
        print(usage)


if __name__ == "__main__":
    try:
        run()
    except Exception as err:  # noqa: BLE001 - redact provider details
        print(type(err).__name__)
        raise SystemExit(1) from None
