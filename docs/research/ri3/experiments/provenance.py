"""Derive per-field evidence for accepted predictions, with explicit ambiguity flags."""

import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "implementations")
from tracker import step, valid


def link(turn, i, key, value):
    text = turn["text"]
    matches = [
        list(m.span())
        for m in re.finditer(
            r"(?<!\w)" + re.escape(value) + r"(?!\w)", text, re.IGNORECASE
        )
        if m.group().lower() == value
    ]
    return {
        "turn": i,
        "speaker": turn["speaker"],
        "sha256": hashlib.sha256(text.encode()).hexdigest(),
        "field": key,
        "value": value,
        "intervals": matches,
        "unique": len(matches) == 1,
    }


def audit(run):
    data = list(
        map(
            json.loads,
            Path("datasets/inputs", run["part"] + ".jsonl").read_bytes().splitlines(),
        )
    )
    ledger = []
    for j, d in enumerate(data):
        state = {}
        pointers = {}
        for i, (turn, r) in enumerate(
            zip(d["turns"], run["rows"][str(j)], strict=True)
        ):
            event = r["event"]
            if not valid(state, turn, i, event):
                continue
            record = {
                "discussion": j,
                "index": i,
                "by": turn["speaker"],
                "op": event["op"],
                "target": event["target"],
                "links": [],
            }
            for n, it in enumerate(event["items"]):
                rid = event["target"] or f"{i}:{n}"
                for key in ("action", "object", "condition"):
                    if not it[key]:
                        pointers.pop((rid, key), None)
                        continue
                    inherited = event["op"] == "UPDATE" and state[rid][key] == it[key]
                    if not inherited:
                        pointers[rid, key] = link(turn, i, key, it[key])
                    record["links"].append(
                        {"id": rid, "inherited": inherited, **pointers[rid, key]}
                    )
            ledger.append(record)
            state = step(state, turn, i, event)
    return ledger


if __name__ == "__main__":
    for p in sorted(Path("predictions").glob("*.json")):
        run = json.loads(p.read_bytes())
        if "env" not in run:
            continue
        ledger = audit(run)
        links = [v for r in ledger for v in r["links"]]
        report = {
            "source": hashlib.sha256(p.read_bytes()).hexdigest(),
            "accepted": len(ledger),
            "lexical": len(links),
            "unique": sum(v["unique"] for v in links),
            "inherited": sum(v["inherited"] for v in links),
            "events": ledger,
        }
        Path("results", "links-" + p.name).write_bytes(
            (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode()
        )
