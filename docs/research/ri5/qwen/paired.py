"""Replay independent, one-turn wrapper repairs without altering the saved trajectory."""

import json
import sys
from collections import Counter
from contextlib import chdir
from pathlib import Path

HERE = Path(__file__).resolve().parent
RI4 = HERE.parents[1] / "ri4"


def unwrap(raw, unique):
    try:
        obj = json.loads(raw, object_pairs_hook=unique)
    except ValueError:
        return raw, False
    if isinstance(obj, list) and len(obj) == 1 and isinstance(obj[0], list):
        return json.dumps(obj[0], ensure_ascii=False), True
    return raw, False


def operation(raw, named, codes):
    try:
        x = json.loads(raw)
    except ValueError:
        return None
    if not isinstance(x, list) or not x:
        return None
    first = x[0]
    if named:
        return first if first in codes else None
    return codes[first] if type(first) == int and 0 <= first < len(codes) else None


def run(score, a, b):
    engine = score.engine
    codes = engine.c.CODES
    arms = [a, b]
    data = [score.read("runs/dev-" + arm + ".json")["rows"] for arm in arms]
    pairs = []
    for j, d in enumerate(score.rows("dev")):
        states = [{}, {}]
        traces = [arm[str(j)] for arm in data]
        for arm, trace in zip(arms, traces, strict=True):
            score.extra(d, trace, arm)
        turns = [{k: t[k] for k in ["speaker", "text"]} for t in d["turns"]]
        for i, t in enumerate(d["turns"]):
            if json.dumps(states[0]) == json.dumps(states[1]):
                queries = [
                    engine.make({"turns": turns, "state": s}, i, m)
                    for m, s in zip(arms, states, strict=True)
                ]
                queries[0]["examples"] = [
                    [text, [codes[ex[0]], *ex[1:]]]
                    for text, ex in queries[0]["examples"]
                ]
                assert queries[0] == queries[1]
                gold = {k: t[k] for k in ("op", "target", "items")}
                row = {
                    "project": j,
                    "turn": i,
                    "operation": t["op"],
                    "live_target": t["target"] in states[0]
                    if isinstance(t["target"], str)
                    else False,
                }
                for m, s, tr in zip(arms, states, traces, strict=True):
                    call = tr[i]["calls"][0]
                    raw = call["raw"]
                    fixed, wrapped = unwrap(raw, engine.unique)
                    event = engine.decode(fixed, s, m)
                    pred = operation(fixed, m in engine.NAMED, codes)
                    row[m] = {
                        "id": call["prompt_sha"],
                        "wrapped": wrapped,
                        "strict": operation(raw, m in engine.NAMED, codes) == t["op"],
                        "pred": pred,
                        "correct": pred == t["op"],
                        "exact": event == gold,
                    }
                pairs.append(row)
            states = [
                score.step(s, t, i, tr[i]["event"])
                for s, tr in zip(states, traces, strict=True)
            ]
    results = {}
    for group, subset in [
        ("all", pairs),
        ("edits", [x for x in pairs if x["operation"] in ("UPDATE", "REPLACE")]),
    ]:
        results[group] = {
            "n": len(subset),
            "live": sum(x["live_target"] for x in subset),
        }
        for field in ["strict", "correct", "exact"]:
            results[group][field] = dict(
                Counter("".join(str(int(r[m][field])) for m in arms) for r in subset)
            )
    print(a, b, results)
    return {"results": results, "pairs": pairs}


if __name__ == "__main__":
    with chdir(RI4):
        sys.path.insert(0, str(RI4))
        import score

        data = {a + b: run(score, a, b) for a, b in [("B0", "C0"), ("B2", "C2")]}
    (HERE / "paired.json").write_bytes((json.dumps(data, indent=2) + "\n").encode())
