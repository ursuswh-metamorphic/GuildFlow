"""Offline oracle diagnostic, never a semantic predictor."""

import json
from collections import Counter
from pathlib import Path

import horizon_en
import horizon_mix
import horizon_vi
from dst_ref import snapshots
from neural_patch import Memory, spans, template
from tracker import PASSIVE


def inspect(module):
    turns = module.turns()
    before = {}
    cancelled = None
    counts = Counter()
    rows = []
    for n, ((a, x, es), after) in enumerate(
        zip(turns, snapshots(turns), strict=True), 1
    ):
        votes = {k for k, v in before.items() if v["votes"].get(a) == "CONFIRM"}
        codes = template(x, es, list(before), votes, cancelled)
        singleton = template(
            x, es, list(before), votes if len(votes) == 1 else set(), cancelled
        )
        tag = "indirect" if "indirect" in module.tags().get(n, []) else "direct"
        if any(e[0] not in PASSIVE for e in es):
            counts[tag] += 1
            ids = {m[0] for m in spans(x)[0]}
            possible = ids | set(before)
            values = {m[0] for m in spans(x)[1]}
            extended = all(
                k in possible and (not v or v in possible or v in values)
                for _, k, v in es
            )
            counts[tag + "_extended"] += int(extended)
            rec = {"n": n, "group": tag, "extended": extended}
            for name, c in [("original", codes), ("singleton", singleton)]:
                m = Memory()
                m.state = before
                m.cancelled = cancelled
                ok = m.apply(a, x, c) == es and m.state == after
                counts[tag + "_" + name] += int(ok)
                rec[name] = ok
                rec[name + "_oracle"] = c
            rows.append(rec)
        for op, k, _ in es:
            if op == "CANCEL":
                cancelled = k
        before = after
    return {"counts": counts, "rows": rows}


def faults():
    examples = [
        ("report", "Bea", "Dan supports B.", [("CONFIRM", "id0", "")]),
        ("pronoun", "Bea", "I support B.", [("CONFIRM", "id0", "")]),
        ("unregistered", "Other", "I support B.", [("CONFIRM", "id1", "")]),
        ("wrong_actor", "Dan", "Cancel B.", [("CANCEL", "id0", "")]),
        ("invalid_date", "Ari", "Move B to 2029-02-31.", [("UPDATE", "id0", "d0")]),
        ("mixed_passive", "Bea", "B.", [("NOOP", "", ""), ("CONFIRM", "id0", "")]),
        ("bad_type", "Ari", "Cancel B.", [("CANCEL", [], "")]),
        (
            "rollback",
            "Ari",
            "Cancel B.",
            [("CANCEL", "id0", ""), ("UNKNOWN", "id0", "")],
        ),
    ]
    out = []
    for name, a, text, code in examples:
        m = Memory()
        for target in ["I", "B"]:
            assert m.apply("Ari", target + " 2029-01-01", [("ADD", "id0", "d0")])
        before = m.state
        try:
            result = m.apply(a, text, code)
        except (TypeError, ValueError) as err:
            result = type(err).__name__
        out.append([name, result, before != m.state])
    return out


if __name__ == "__main__":
    results = {m.__name__: inspect(m) for m in [horizon_en, horizon_vi, horizon_mix]}
    print([r["counts"] for r in results.values()])
    results["injections"] = faults()
    print(results["injections"])
    Path("nd_oracle.json").write_bytes((json.dumps(results, indent=1) + "\n").encode())
