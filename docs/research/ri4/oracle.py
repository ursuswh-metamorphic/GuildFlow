"""Fixed-output interventions on RI3 dev + val only, no prompt or model calls."""

import copy
import json
import sys
from pathlib import Path

sys.path[:0] = ["../ri3/implementations", "../ri3/experiments"]
from tracker import step


def simulate(d, series, mode):
    live, gold = {}, {}
    hit = available = refs = 0
    for i, (g, r) in enumerate(zip(d["turns"], series, strict=True)):
        t = {k: g[k] for k in ("speaker", "text")}
        label = {k: g[k] for k in ("op", "items", "target")}
        e = copy.deepcopy(r["event"])
        if mode == "teacher":
            live = gold
        if mode == "seed" and i == 1:
            live = gold
        if g["target"]:
            refs += 1
            available += g["target"] in live
            if mode == "retrieve" and g["target"] not in live:
                live = {**live, g["target"]: gold[g["target"]]}
        if mode == "graph":
            # Restore missing nodes and active topology while retaining predicted slots on shared IDs.
            live = {
                k: {**live.get(k, v), "speaker": v["speaker"], "stances": v["stances"]}
                for k, v in gold.items()
            }
        if mode == "all":
            e = label
        if mode == "extract":
            e = {**label, "target": e.get("target", "")}
        if mode == "edit":
            e = (
                label
                if g["op"] not in ("UPDATE", "REPLACE")
                else {**label, "items": e.get("items", [])}
            )
        if mode == "op_target":
            e = {**label, "items": e.get("items", [])}
        if e and mode in ("op", "target", "items"):
            e[mode] = label[mode]
        if mode == "condition" and e and len(e["items"]) == len(g["items"]):
            for p, y in zip(e["items"], g["items"]):
                p["condition"] = y["condition"]
        live = step(live, t, i, e)
        gold = step(gold, t, i, label)
        hit += live == gold
    return hit, available, refs, len(series)


def main():
    report = {}
    for part in ["dev", "val"]:
        docs = list(
            map(
                json.loads,
                Path(f"../ri3/datasets/{part}.jsonl").read_bytes().splitlines(),
            )
        )
        run = json.loads(Path(f"../ri3/predictions/{part}-compact.json").read_bytes())
        out = {}
        for mode in [
            "free",
            "target",
            "extract",
            "edit",
            "op_target",
            "op",
            "items",
            "condition",
            "retrieve",
            "graph",
            "seed",
            "teacher",
            "all",
        ]:
            rows = [simulate(d, run["rows"][str(i)], mode) for i, d in enumerate(docs)]
            out[mode] = dict(
                zip(("exact", "liveTargets", "refs", "turns"), map(sum, zip(*rows)))
            )
        assert out["all"]["exact"] == out["all"]["turns"]
        assert (
            out["free"]["exact"]
            == json.loads(Path(f"../ri3/results/{part}-compact.json").read_bytes())[
                "selective"
            ]["counts"]["jga"]
        )
        print(part, {k: (v["exact"], v["liveTargets"]) for k, v in out.items()})
        report[part] = out
    Path("oracle.json").write_bytes((json.dumps(report, indent=2) + "\n").encode())


if __name__ == "__main__":
    main()
