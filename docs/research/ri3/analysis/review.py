"""Independent scoring stress test. Read only RI-3 dev and val, no inference."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = (
    Path(sys.argv[1]).resolve()
    if len(sys.argv) > 1
    else Path(__file__).resolve().parents[1]
)
sys.path.insert(0, str(ROOT / "implementations"))
from tracker import step, valid


def key(event):
    # Canonical sorting of atoms preserves multiplicity while ignoring order.
    return (
        event["op"],
        event["target"],
        sorted(json.dumps(a, sort_keys=True) for a in event["items"]),
    )


def stress(d, variant):
    turns = d["turns"]
    mutable = [i for i, t in enumerate(turns) if t["op"] not in {"CLARIFY", "NOOP"}]
    first, last = mutable[0], mutable[-1]
    ref = {}
    pred = {}
    missed = []
    counts = Counter()
    for i, t in enumerate(turns):
        turn = {f: t[f] for f in ("speaker", "text")}
        event = {f: t[f] for f in ("op", "target", "items")}
        if not valid(ref, turn, i, event):
            raise ValueError("Bad reference")
        previous = ref
        ref = step(ref, turn, i, event)
        proposal = event
        if (
            (variant == "drop_first" and i == first)
            or (variant == "drop_last" and i == last)
            or (variant == "omit_clarify" and event["op"] == "CLARIFY")
        ):
            proposal = {"op": "NOOP", "target": "", "items": []}
        if variant == "reverse_and" and len(event["items"]) == 2:
            proposal = {**event, "items": event["items"][::-1]}
        accepted = valid(pred, turn, i, proposal)
        pred = step(pred, turn, i, proposal)
        if pred != ref:
            missed.append(i)
        counts.update(
            n=1,
            ordered_correct=int(proposal == event),
            unordered_correct=int(key(proposal) == key(event)),
            rejected=int(not accepted),
            state_exact=int(ref == pred),
            changed=int(ref != previous),
            changed_exact=int(ref != previous and ref == pred),
            idle_exact=int(ref == previous and ref == pred),
        )
    return {"dialogue": d["id"], "mismatch_indices": missed, "counts": counts}


def run(split):
    folder = ROOT / "datasets"
    p = folder / (split + ".jsonl")
    data = p.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    if sha != json.loads((folder / "freeze.json").read_bytes())["sha256"][p.name]:
        raise ValueError("Changed corpus")
    records = [json.loads(l) for l in data.splitlines()]
    output = {"sha256": sha}
    for v in ("oracle", "drop_first", "drop_last", "omit_clarify", "reverse_and"):
        obs = [stress(row, v) for row in records]
        total = Counter()
        for row in obs:
            total.update(row["counts"])
        output[v] = {"totals": total, "cases": obs}
        print(split, v, dict(total))
    return output


if __name__ == "__main__":
    report = {k: run(k) for k in ["dev", "val"]}
    Path(__file__).with_name("review.json").write_bytes(
        (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    )
