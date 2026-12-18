"""Post-hoc label sensitivity. Do not use for selection or alter frozen labels."""

import hashlib
import json
import sys
from collections import Counter
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RI3 = ROOT.parents[1] / "ri3"
sys.path[:0] = [str(RI3 / "experiments"), str(RI3 / "implementations")]
from evaluate import aggregate, count, summarize
from tracker import step, valid


def inspect_policy(docs):
    alternate = deepcopy(docs)
    totals = Counter()
    for frozen, adjusted in zip(docs, alternate, strict=True):
        original, revised = {}, {}
        for i, (a, b) in enumerate(
            zip(frozen["turns"], adjusted["turns"], strict=True)
        ):
            key = a["target"]
            if a["op"] == "UPDATE":
                totals["updates"] += 1
                if original[key]["logic"] == "AND" and a["items"][0]["logic"] != "AND":
                    totals["immediate_and_loss"] += 1
                if revised[key]["logic"] == "AND" and b["items"][0]["logic"] != "AND":
                    b["items"][0]["logic"] = "AND"
                    totals["affected_updates"] += 1

            def advance(state, turn, index=i):
                msg = {k: turn[k] for k in ("speaker", "text")}
                event = {k: turn[k] for k in ("op", "target", "items")}
                if not valid(state, msg, index, event):
                    raise ValueError("RI-3 trajectory rejected")
                return step(state, msg, index, event)

            original = advance(original, a)
            revised = advance(revised, b)
            totals["turns"] += 1
            totals["different_snapshots"] += int(original != revised)
        totals["affected_projects"] += int(frozen != adjusted)
    return dict(totals), alternate


def sensitivity(docs, run):
    """Call only with a complete scored archive. No labels or example IDs returned."""
    totals, alternate = inspect_policy(docs)
    result = {"audit": totals}
    for label, corpus in (("frozen", docs), ("carry_and", alternate)):
        metrics = summarize(
            aggregate(
                count(run["rows"][str(i)], d, "selective")[0]
                for i, d in enumerate(corpus)
            )
        )
        result[label] = {k: metrics[k] for k in ("f1", "delta", "jga", "correction")}
    return result


if __name__ == "__main__":
    digests = json.loads((ROOT / "freeze.json").read_bytes())["sha256"]
    for split in ("dev", "val"):
        path = ROOT / (split + ".jsonl")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digests[path.name]:
            raise ValueError("hash mismatch")
        rows = list(map(json.loads, raw.splitlines()))
        before = deepcopy(rows)
        audit, changed = inspect_policy(rows)
        print(split, audit)
        assert before == rows
        assert inspect_policy(changed)[0].get("affected_updates", 0) == 0
        oracle = {
            "rows": {
                str(i): [
                    {"event": {k: t[k] for k in ("op", "target", "items")}}
                    for t in d["turns"]
                ]
                for i, d in enumerate(rows)
            }
        }
        print("frozen oracle", sensitivity(rows, oracle))
