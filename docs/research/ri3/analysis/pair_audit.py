"""Exploratory, after lock. No model calls or selection. Run from RI-3."""

import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, "experiments")
from evaluate import corpus, event_key, step, valid


def trajectory(turns, predictions):
    state, gold = {}, {}
    trace = []
    for i, (row, turn) in enumerate(zip(predictions, turns, strict=True)):
        t = {k: turn[k] for k in ("speaker", "text")}
        label = {k: turn[k] for k in ("op", "target", "items")}
        e = row["event"]
        accepted = valid(state, t, i, e)
        state = step(state, t, i, e)
        gold = step(gold, t, i, label)
        trace.append(
            (event_key(e) if accepted else None, event_key(label), state, gold)
        )
    return trace


def audit(rows):
    pairs = defaultdict(list)
    for i, d in enumerate(corpus("test")):
        turns = d["turns"]
        inputs = [(t["speaker"], t["text"]) for t in turns]
        pairs[d["pair"]].append((inputs, trajectory(turns, rows[str(i)])))
    obs = {}
    for name, ((a, x), (b, y)) in pairs.items():
        (j,) = [i for i, (u, v) in enumerate(zip(a, b, strict=True)) if u != v]
        obs[name] = {
            "turnIndex": j,
            "prefixPredEqual": all(
                u[0] == v[0] and u[2] == v[2] for u, v in zip(x[:j], y[:j], strict=True)
            ),
            "goldEventDiffers": x[j][1] != y[j][1],
            "acceptedOutputDiffers": x[j][0] != y[j][0],
            "bothEventsRight": all(z[j][0] == z[j][1] for z in (x, y)),
            "goldStateDiffers": x[j][3] != y[j][3],
            "outputStateDiffers": x[j][2] != y[j][2],
            "bothStatesRight": all(z[j][2] == z[j][3] for z in (x, y)),
            "bothFinalStatesRight": all(z[-1][2] == z[-1][3] for z in (x, y)),
        }
    return {
        "pairs": obs,
        "counts": {
            k: sum(v[k] for v in obs.values())
            for k in next(iter(obs.values()))
            if k != "turnIndex"
        },
    }


if __name__ == "__main__":
    report = {}
    for path in sorted(Path("predictions").glob("test-*.json")):
        result = audit(json.loads(path.read_bytes())["rows"])
        report[path.stem] = result
        print(path.stem, result["counts"])
    Path("results/pair_audit.json").write_bytes(
        (json.dumps(report, indent=2) + "\n").encode()
    )
