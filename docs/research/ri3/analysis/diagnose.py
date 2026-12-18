"""Separate emitted operation, decoded slots and accepted state. Read saved outputs only."""

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, "implementations")
sys.path.insert(0, "experiments")
from evaluate import corpus, sha
from tracker import step, valid


def examine(p):
    run = json.loads(p.read_bytes())
    totals = Counter()
    conf = Counter()
    for j, d in enumerate(corpus(run["part"])):
        state = {}
        for i, (r, t) in enumerate(zip(run["rows"][str(j)], d["turns"], strict=True)):
            prompt = {k: t[k] for k in ("speaker", "text")}
            ev = r["event"]
            op = ev.get("op", "UNPARSED") if isinstance(ev, dict) else "UNPARSED"
            if not isinstance(op, str):
                op = "INVALID"
            reason = (
                "accepted"
                if valid(state, prompt, i, ev)
                else "lexical"
                if valid(state, prompt, i, ev, "span")
                else "schema_or_reference"
                if ev
                else "decode"
            )
            totals[reason] += 1
            conf[t["op"] + " -> " + op] += 1
            totals["raw_op_hits"] += int(op == t["op"])
            totals["idle_to_nonidle"] += int(
                t["op"] in ("NOOP", "CLARIFY")
                and op in ("ADD", "UPDATE", "REPLACE", "WITHDRAW", "CONFIRM", "CONTEST")
            )
            if t["op"] == "ADD":
                totals["add_turns"] += 1
                totals["add_detected"] += int(op == "ADD")
                totals["add_accepted"] += int(op == "ADD" and reason == "accepted")
            if op == "ADD" and isinstance(ev.get("items"), list):
                for item in ev["items"]:
                    if isinstance(item, dict):
                        for k in ["action", "object", "condition"]:
                            term = item.get(k)
                            if isinstance(term, str) and term:
                                totals["emitted_terms"] += 1
                                totals["unseen_terms"] += int(
                                    term.lower() not in t["text"].lower()
                                )
            state = step(state, prompt, i, ev)
    return {
        "prediction": sha(p),
        "utterances": sum(conf.values()),
        "counts": totals,
        "confusion": conf,
    }


if __name__ == "__main__":
    report = {
        p.stem: examine(p)
        for p in sorted(Path("predictions").glob("*.json"))
        if "env" in json.loads(p.read_bytes())
    }
    Path("results/diagnostics.json").write_bytes(
        (json.dumps(report, indent=2) + "\n").encode()
    )
    for k, v in report.items():
        print(k, dict(v["counts"]))
