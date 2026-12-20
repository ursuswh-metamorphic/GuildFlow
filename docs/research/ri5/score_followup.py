"""Replay screened records offline. Export only into the ignored review directory."""

import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from jsonschema import Draft202012Validator

from followup import DB, specs
from harness import key
from score_live import normalize, read


def export(db=DB, destination="private/4096.json", limit=4):
    with closing(sqlite3.connect(f"file:{db}?mode=ro", uri=True)) as con:
        rows = con.execute(
            "SELECT k,start,status,ms,raw,usage FROM calls ORDER BY rowid"
        ).fetchall()
    if not rows or len(rows) > limit or any(r[2] == "pending" for r in rows):
        raise ValueError("incomplete or oversized journal")
    origin = rows[0][1]
    clean = [
        {
            "digest": k,
            "start_delta_s": round(start - origin, 3),
            "status": status,
            "ms": ms,
            "raw": raw,
            "usage": json.loads(usage),
        }
        for k, start, status, ms, raw, usage in rows
    ]
    Path(destination).write_bytes(
        (json.dumps(clean, ensure_ascii=False, indent=2) + "\n").encode()
    )
    return clean


def score(rows):
    cases = specs()
    gold = read("batch_key")[2]
    if len(rows) > 4:
        raise ValueError("dispatch cap")
    scores = {}
    prev = None
    for i, r in enumerate(rows):
        if r["digest"] != key(cases[i]):
            raise ValueError("wrong request")
        if prev is not None and r["start_delta_s"] - prev < 64.999:
            raise ValueError("dispatch spacing")
        prev = r["start_delta_s"]
        name = ["default", "minimal", "split", "split"][i]
        acc = scores.setdefault(
            name,
            {
                "exact": 0,
                "attempted": 0,
                "wrong": [],
                "input": 0,
                "output": 0,
                "thinking": 0,
                "total": 0,
                "ms": 0,
            },
        )
        start, end = [(0, 10), (0, 10), (0, 5), (5, 10)][i]
        usage = r["usage"]
        if usage["actual"] != "gemini-helium":
            raise ValueError("model mismatch")
        if r["status"] == "ok" and usage["finish"] == "FinishReason.STOP":
            answer = json.loads(r["raw"])
            Draft202012Validator(cases[i]["schema"]).validate(answer)
            predictions = answer["answers"]
        else:
            predictions = [[] for _ in range(end - start)]
        for j, pred in enumerate(predictions, start):
            if normalize(pred) == normalize(gold[j]):
                acc["exact"] += 1
            else:
                acc["wrong"].append(j + 1)
        acc["attempted"] += end - start
        acc["ms"] += r["ms"]
        for field in ("input", "output", "thinking", "total"):
            acc[field] = (
                None
                if usage[field] is None or acc[field] is None
                else acc[field] + usage[field]
            )
    return scores


if __name__ == "__main__":
    rows = export() if sys.argv[1:] == ["--export"] else read("helium4096")
    print(json.dumps(score(rows), indent=1))
