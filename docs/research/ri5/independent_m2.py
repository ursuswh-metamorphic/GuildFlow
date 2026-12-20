"""Independent M2 audit, from RI5 root. No model dependencies, no test path."""

import json
import re
from pathlib import Path

LABELS = ["ADD", "UPDATE", "REVOKE", "CONFIRM", "REJECT", "CLARIFY", "NOOP"]


def check():
    runs = json.loads(Path("ops.json").read_bytes())
    for split in ("dev", "validation"):
        docs = [
            json.loads(line)
            for line in Path("data", split + ".jsonl").read_bytes().splitlines()
        ]
        gold = {(r["project"], r["turn"]): set(r["ops"]) for r in docs}
        assert len(docs) == len(gold) == 384
        print(
            split,
            "unique after replacing digits",
            len({re.sub(r"\d+", "#", r["text"]) for r in docs}),
        )
        for m in ["constant", "majority", "nearest", "cue1", "cueAll"]:
            arm = runs[split + "-" + m]
            assert len(arm["raw"]) == len(gold)
            pred = {}
            for k, t, g, p in arm["raw"]:
                assert set(g) == gold[k, t] and set(g) <= set(LABELS)
                assert p and set(p) <= set(LABELS) and len(set(p)) == len(p)
                pred[k, t] = set(p)
            assert pred.keys() == gold.keys()
            for n in (8, 16, 32, 64, 128):
                a = arm["prefix"][str(n)]
                ids = [i for i in gold if i[1] <= n]
                exact = sum(pred[i] == gold[i] for i in ids)
                assert len(ids) == a["n"] == 3 * n and exact == a["exact"]
                sums = [0.0, 0.0, 0.0]
                for label in LABELS:
                    gset = {i for i in ids if label in gold[i]}
                    pset = {i for i in ids if label in pred[i]}
                    hit = len(gset & pset)
                    p, r = len(pset), len(gset)
                    vals = [
                        hit / max(1, p),
                        hit / max(1, r),
                        2 * hit / max(1, p + r),
                        r,
                    ]
                    assert all(
                        abs(x - y) < 1e-10
                        for x, y in zip(vals, a["by_class"][label], strict=True)
                    )
                    for j in range(3):
                        sums[j] += vals[j]
                assert all(
                    abs(v / 7 - a[k]) < 1e-10 for v, k in zip(sums, "prf", strict=True)
                )
            print(m, round(a["f"], 5), exact)
            if m == "cueAll" and split == "validation":
                keys = [
                    (r["project"], r["turn"])
                    for r in docs
                    if "backdrop" in r["text"].lower()
                ]
                print(
                    "backdrop total, predicted and actual REVOKE",
                    len(keys),
                    sum("REVOKE" in pred[i] for i in keys),
                    sum("REVOKE" in gold[i] for i in keys),
                )


if __name__ == "__main__":
    check()
