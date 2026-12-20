"""Deterministic replay of extraction experiments. No network or oracle path."""

import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import bench
import challenge
import transfer
from measure import prf, run
from semantic import Semantic
from tracker import PASSIVE, Tracker


def metrics(traces):
    rows = [r for tr in traces for r in tr["rows"]]

    def bag(field, r, mode):
        return Counter(
            e[0] if mode == "op" else tuple(e)
            for e in r[field]
            if mode != "active" or e[0] not in PASSIVE
        )

    out = {}
    for mode in ("all", "active", "op"):
        pred, truth, hit = Counter(), Counter(), Counter()
        for r in rows:
            a, b = bag("pred", r, mode), bag("gold", r, mode)
            pred += a
            truth += b
            hit += a & b
        if mode == "op":
            classes = {
                k: prf(hit[k], pred[k], truth[k])
                for k in sorted(truth.keys() | pred.keys())
            }
            out["classes"] = classes
            out["macro"] = sum(v["f1"] for v in classes.values()) / len(classes)
        else:
            out[mode] = prf(sum(hit.values()), sum(pred.values()), sum(truth.values()))
    out.update(
        n=len(rows),
        exact=sum(r["pred"] == r["gold"] for r in rows),
        jga=sum(r["exact"] for r in rows) / len(rows),
        ends=sum(t["rows"][-1]["exact"] for t in traces),
        unrelated=[
            sum(len(r["wrong"]) for r in rows),
            sum(r["unrelated"] for r in rows),
        ],
        unsafe=sum(r["unsafe"] for r in rows),
        holds=sum(r["held"] or any(e[0] == "CLARIFY" for e in r["pred"]) for r in rows),
        references=[
            sum(
                [e[1] for e in r["pred"]] == [e[1] for e in r["gold"]]
                for r in rows
                if r["ref"]
            ),
            sum(r["ref"] for r in rows),
        ],
    )
    return out


def evaluate(factory, extra=()):
    groups = {}
    with patch("measure.Tracker", factory):
        for s, l, ts in (*bench.streams(), *transfer.streams(), *extra):
            trace = run("B6", ts)
            for r in trace["rows"]:
                del r["ns"]
            groups.setdefault(s, {})[l] = trace
    return {
        s: {
            "total": metrics(list(d.values())),
            "by_language": {k: metrics([v]) for k, v in d.items()},
            "traces": d,
        }
        for s, d in groups.items()
    }


def experiment():
    digest = sha256(
        Path("transfer.py").read_bytes().replace(b"\r\n", b"\n")
    ).hexdigest()
    assert digest.upper() in Path("26_EXTRACTION_PROTOCOL.md").read_text(
        encoding="utf8"
    )
    return {
        name: {"scores": evaluate(factory), "pairs": challenge.probe(("B6",), factory)}
        for name, factory in (("baseline", Tracker), ("E1", Semantic))
    }


def report(data):
    for name, arm in data.items():
        for s, obj in arm["scores"].items():
            m = obj["total"]
            print(
                name,
                s,
                *(round(m[k]["f1"], 3) for k in ("all", "active")),
                round(m["macro"], 3),
                m["exact"],
                round(m["jga"], 3),
                m["ends"],
                m["unrelated"],
                m["unsafe"],
                m["holds"],
                m["references"],
            )
        print(
            "changes",
            *[
                sum(r["changed"] for r in arm["pairs"] if r["control"] == c)
                for c in (True, False)
            ],
        )


if __name__ == "__main__":
    data = experiment()
    report(data)
    Path("e1.json").write_bytes(
        (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    )
