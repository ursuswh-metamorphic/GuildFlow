"""Offline, development-only extraction ablation. No provider or model execution."""

import json
import os
import sys
from collections import Counter
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RI3 = ROOT.parent / "ri3"
sys.path[:0] = [str(RI3 / "implementations"), str(RI3 / "experiments")]
from evaluate import corpus, count, sha, summarize


def proposition_audit(rows, docs):
    """Measure surface capacity, never predict events using these gold fields."""
    data = []
    for r in rows:
        t = docs[r["id"]]["turns"][r["i"]]
        assert r["speaker"] == t["speaker"]
        assert r["prompt"] == "Title: Project. Section: . Content: " + t["text"]
        units = json.loads(r["raw"])
        match = []
        for item in t["items"]:
            slots = [item[f] for f in ("action", "object", "condition") if item[f]]
            match.append(
                [
                    j
                    for j, u in enumerate(units)
                    if all(s in u.casefold() for s in slots)
                ]
            )

        # Exhaustive assignment for 0-2 requirements and tiny arrays.
        def capacity(i, used, match=match):
            if i == len(match):
                return 0
            return max(
                [capacity(i + 1, used)]
                + [1 + capacity(i + 1, used | {j}) for j in match[i] if j not in used]
            )

        data.append(
            {
                "id": r["id"],
                "turn": r["i"],
                "gold_count": len(match),
                "units": units,
                "literal_matches": match,
                "distinct": capacity(0, set()),
                "reusable": sum(map(bool, match)),
            }
        )
    return data


def evaluate():
    # Run as a standalone process because RI-3 has its own tracker.py.
    os.chdir(RI3)
    docs = corpus("dev")
    reg = json.loads(Path("results/registry.json").read_bytes())["runs"]
    atom = json.loads(Path("analysis/atom.json").read_bytes())
    assert atom["input_sha256"] == sha("datasets/inputs/dev.jsonl")
    assert (
        atom["model_sha256"]
        == "d8d4d9be60d0150243c38d3d632432df197a7dac1cbb9229bd2c1bca033866e3"
    )
    audit = proposition_audit(atom["rows"], {d["id"]: d for d in docs})
    keyed = {(r["id"], r["turn"]): r for r in audit}
    assert len(keyed) == len(audit) == 10
    out = {"audit": audit, "atom_sha": sha("analysis/atom.json"), "arms": {}}
    for arm in ("direct", "select", "compact", "flat", "flatdemo", "gate"):
        f = f"predictions/dev-{arm}.json"
        assert reg["dev-" + arm]["sha256"] == sha(f)
        run = json.loads(Path(f).read_bytes())
        for policy in ("all", "en", "unit", "reuse", "literal"):
            totals = Counter()
            decisions = []
            for i, d in enumerate(docs):
                if policy != "all" and d["lang"] != "en":
                    continue
                rows = deepcopy(run["rows"][str(i)])
                for j, (r, t) in enumerate(zip(rows, d["turns"], strict=True)):
                    units = (
                        keyed[(d["id"], j)]["units"]
                        if policy in ("unit", "reuse")
                        else [t["text"]]
                    )
                    items = r["event"].get("items", [])

                    def supports(unit, item):
                        return all(
                            item[k] in unit.casefold()
                            for k in ("action", "object", "condition")
                            if item[k]
                        )

                    witness = [
                        [n for n, u in enumerate(units) if supports(u, item)]
                        for item in items
                    ]
                    assert len(witness) <= 2
                    keep = all(witness) and (
                        policy != "unit"
                        or len({n for w in witness for n in w}) >= len(items)
                    )
                    if items:
                        decisions.append(
                            {
                                "id": d["id"],
                                "turn": j,
                                "items": items,
                                "matching_indices": witness,
                                "hold": not keep
                                and policy in ("literal", "unit", "reuse"),
                            }
                        )
                    if policy in ("literal", "unit", "reuse") and not keep:
                        r["event"] = {}
                c, _ = count(rows, d, "selective")
                totals.update(c)
            metrics = summarize(totals)
            if policy == "all":
                assert metrics == reg["dev-" + arm]["metrics"]
            calls = totals["calls"]
            tokens = totals["tokensIn"] + totals["tokensOut"]
            if policy in ("unit", "reuse"):
                calls += len(audit)
                tokens += (
                    atom["totals"]["input_tokens"] + atom["totals"]["output_tokens"]
                )
            out["arms"][arm + "-" + policy] = {
                "sha": sha(f),
                "decisions": decisions,
                "metrics": metrics,
                "totals": totals,
                "sequences": calls,
                "tokens": tokens,
            }
            if policy in ("all", "en") or arm == "gate":
                print(
                    arm,
                    policy,
                    totals["match"],
                    totals["pred"],
                    totals["gold"],
                    totals["condition"],
                    totals["atomicity"],
                    totals["accepted"],
                    totals["jga"],
                    calls,
                    tokens,
                )
    return out


if __name__ == "__main__":
    result = evaluate()
    (ROOT / "nx_results.json").write_bytes(
        (json.dumps(result, indent=1, sort_keys=True) + "\n").encode()
    )
