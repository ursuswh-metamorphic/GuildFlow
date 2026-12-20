"""Score causal decisions and replay isolated oracle interventions."""

import json
from collections import Counter
from copy import deepcopy
from pathlib import Path
from time import perf_counter_ns

from bench import streams
from dst_ref import snapshots
from extract import ids, predict
from tracker import EDITS, MODES, PASSIVE, Tracker


def prf(t, p, g):
    return {
        "hit": t,
        "pred": p,
        "gold": g,
        "precision": t / p if p else 0,
        "recall": t / g if g else 0,
        "f1": 2 * t / (p + g) if p + g else 0,
    }


def run(mode, turns):
    model = Tracker(mode.split(":")[0])
    rows = []
    before = {}
    for n, ((actor, text, gold), goal) in enumerate(
        zip(turns, snapshots(turns), strict=True), 1
    ):
        start = perf_counter_ns()
        if mode.endswith(":state"):
            model.state = deepcopy(before)
        oracle = None
        if mode.endswith(":events"):
            oracle = gold
        if mode.endswith(":ref"):
            oracle = predict(actor, text)
            for e, g in zip(oracle, gold, strict=False):
                if e[1].startswith("@"):
                    e[1] = g[1]
        if mode.endswith(":intent"):
            oracle = deepcopy(gold)
            for e in oracle:
                if (
                    e[1]
                    and e[1] not in ids(text)
                    and e[0] not in ("ADD", "DEPEND", "UPDATE")
                ):
                    if e[0] == "RESTORE":
                        e[1] = "@cancel"
                    elif e[0] == "WITHDRAW" and len(gold) == 1 and n > 1:
                        # Query semantics from the oracle, no target identity supplied.
                        e[1] = (
                            "@yes"
                            if before[e[1]]["votes"][actor] == "CONFIRM"
                            else "@no"
                        )
                    else:
                        e[1] = "@first"
        old = model.state
        pred, held = model.step(actor, text, oracle, mode.endswith(":one"))
        ns = perf_counter_ns() - start
        targets = {e[1] for e in gold}
        unrelated = (old.keys() | model.state.keys()) - targets
        wrong = [k for k in sorted(unrelated) if old.get(k) != model.state.get(k)]
        ref = any(e[1] and e[1] not in ids(text) for e in gold)
        rows.append(
            {
                "n": n,
                "pred": pred,
                "gold": gold,
                "held": held,
                "ref": ref,
                "edit": any(e[0] in EDITS - {"ADD"} for e in gold),
                "unrelated": len(unrelated),
                "wrong": wrong,
                "exact": model.state == goal,
                "drift": sorted(
                    k
                    for k in goal.keys() | model.state.keys()
                    if model.state.get(k) != goal.get(k)
                ),
                "unsafe": all(e[0] in PASSIVE for e in gold) and model.state != old,
                "ns": ns,
            }
        )
        before = goal
    return {"rows": rows, "bytes": model.size, "checks": model.checks}


def summary(traces):
    rows = [r for t in traces for r in t["rows"]]

    def bag(k, op=False):
        return Counter(e[0] if op else tuple(e) for e in k)

    def counts(op):
        t, p, g = Counter(), Counter(), Counter()
        for r in rows:
            a, b = bag(r["pred"], op), bag(r["gold"], op)
            t += a & b
            p += a
            g += b
        return t, p, g

    t, p, g = counts(True)
    classes = {k: prf(t[k], p[k], g[k]) for k in sorted(p.keys() | g.keys())}

    def subset(k):
        group = [r for r in rows if r[k]]
        return [
            sum(
                (
                    r["pred"] == r["gold"]
                    if k == "edit"
                    else [e[1] for e in r["pred"]] == [e[1] for e in r["gold"]]
                )
                for r in group
            ),
            len(group),
        ]

    horizons = {}
    for h in (16, 32, 64, 128):
        horizons[h] = {
            "jga": sum(r["exact"] for t in traces for r in t["rows"][:h])
            / (len(traces) * h),
            "ends": sum(t["rows"][h - 1]["exact"] for t in traces),
        }
    return {
        "classes": classes,
        "atomic": prf(*(sum(c.values()) for c in counts(False))),
        "macro": sum(x["f1"] for x in classes.values()) / len(classes),
        "horizons": horizons,
        "drop": horizons[16]["jga"] - horizons[128]["jga"],
        "ref": subset("ref"),
        "edit": subset("edit"),
        "unrelated": [
            sum(len(r["wrong"]) for r in rows),
            sum(r["unrelated"] for r in rows),
        ],
        "abstain": sum(
            r["held"] or any(e[0] == "CLARIFY" for e in r["pred"]) for r in rows
        ),
        "unsafe": sum(r["unsafe"] for r in rows),
        "ms": sum(r["ns"] for r in rows) / 1e6,
        "bytes": sum(t["bytes"] for t in traces),
        "checks": sum(t["checks"] for t in traces),
    }


def main():
    out = {}
    for mode in (
        *MODES,
        "B0:one",
        "B0:intent",
        "B1:intent",
        "B2:intent",
        "B6:intent",
        "B6:ref",
        "B6:events",
        "B6:state",
        "B0:events",
    ):
        groups = {}
        for s, l, ts in streams():
            groups.setdefault(s, {})[l] = run(mode, ts)
        out[mode] = {}
        for s, d in groups.items():
            a = summary(list(d.values()))
            out[mode][s] = {
                "pooled": a,
                "languages": {l: summary([t]) for l, t in d.items()},
            }
            print(
                mode,
                s,
                round(a["atomic"]["f1"], 3),
                round(a["macro"], 3),
                a["ref"],
                a["edit"],
                round(a["horizons"][128]["jga"], 4),
                a["unrelated"],
                a["unsafe"],
            )
    Path("scores.json").write_text(json.dumps(out, indent=1) + "\n")
    with Path("traces.jsonl").open("w", encoding="utf8") as f:
        for mode in out:
            for s, l, ts in streams():
                trace = run(mode, ts)
                for row in trace["rows"]:
                    row["ns"] = 0
                # Deterministic replay checks every reported decision metric.
                check = summary([trace])
                assert dict(out[mode][s]["languages"][l], ms=0) == check
                print(
                    json.dumps(
                        [mode, s, l, trace], ensure_ascii=False, separators=(",", ":")
                    ),
                    file=f,
                )


if __name__ == "__main__":
    main()
