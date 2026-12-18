"""Run once with validation, then test. No training or tuning on test."""

import gzip
import hashlib
import json
import platform
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

from extract import TERMS, predict

A = ["A0", "A1", "A2", "A3", "current", "H"]
B = [f"B{i}" for i in range(6)]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write(name, data):
    Path(name).write_bytes((json.dumps(data, sort_keys=True, indent=2) + "\n").encode())


def load(part, kind):
    path = Path(f"dataset/{part}.{kind}.jsonl")
    if digest(path) != json.loads(Path("dataset/freeze.json").read_bytes())[path.name]:
        raise ValueError("Split changed")
    return {r["id"]: r for r in map(json.loads, path.read_bytes().splitlines())}


def score(series, gold):
    c = Counter()
    prior = {}
    for (events, state), expected, truth in zip(
        series, gold["events"], gold["states"], strict=True
    ):
        c.update(
            n=1,
            jga=int(state == truth),
            exact=int(events == expected),
            noop=int(not expected),
            fpnoop=int(not expected and bool(events)),
        )
        for tag, fields, select in [
            ("add", TERMS, lambda e: e["op"] == "ADD"),
            ("condition", TERMS, lambda e: e["op"] == "ADD" and e["condition"]),
            ("span", ["start", "end"], lambda e: e["op"] == "ADD"),
            ("negative", TERMS, lambda e: e["op"] == "ADD" and e["polarity"] == "NEG"),
            ("op", ["op"], lambda e: True),
            ("delta", ["op", "target", *TERMS], lambda e: True),
        ]:
            p, g = [
                Counter(tuple(e[k] for k in fields) for e in rows if select(e))
                for rows in (events, expected)
            ]
            c[tag + "Hit"] += (p & g).total()
            c[tag + "Pred"] += p.total()
            c[tag + "Gold"] += g.total()
        for k, v in prior.items():
            if k not in truth:
                c["delete"] += 1
                c["stale"] += int(k in state)
            elif truth[k] == v:
                c["keep"] += 1
                c["lost"] += int(state.get(k) != v)
        for op in ["UPDATE", "REPLACE", "WITHDRAW", "CONFIRM", "CONTEST", "CLARIFY"]:
            for e in expected:
                if e["op"] == op:
                    c[op] += 1
                    c[op + "Hit"] += int(e in events)
        for k, v in truth.items():
            c["live"] += 1
            c["speaker"] += int(state.get(k, {}).get("speaker") == v["speaker"])
        prior = truth
    return c


def div(x, y):
    return round(x / y, 5) if y else None


def metrics(c):
    m = {
        "jga": div(c["jga"], c["n"]),
        "exact": div(c["exact"], c["n"]),
        "precision": div(c["addHit"], c["addPred"]),
        "recall": div(c["addHit"], c["addGold"]),
        "omitted": c["addGold"] - c["addHit"],
        "unsupported": c["addPred"] - c["addHit"],
        "speaker": div(c["speaker"], c["live"]),
        "keep": div(c["keep"] - c["lost"], c["keep"]),
    }
    for k in ["op", "delta", "add"]:
        m[k] = div(2 * c[k + "Hit"], c[k + "Pred"] + c[k + "Gold"])
    for k in ["condition", "span", "negative"]:
        m[k] = div(c[k + "Hit"], c[k + "Gold"])
    return m


def combine(rows):
    c = Counter()
    for row in rows:
        c.update(row)
    return c


def summarize(scores, audit):
    pairs = defaultdict(Counter)
    for key, c in scores.items():
        pairs[audit[key]["pair"]].update(c)
    counts = combine(scores.values())
    sub = {}
    for field in ["language", "domain"]:
        for val in sorted({x[field] for x in audit.values()}):
            group = combine(c for k, c in scores.items() if audit[k][field] == val)
            sub[val] = dict(n=group["n"], **metrics(group))
    return {
        "counts": counts,
        "metrics": metrics(counts),
        "sub": sub,
        "bothExact": sum(c["jga"] == c["n"] for c in pairs.values()),
        "pairs": len(pairs),
    }, list(pairs.values())


def boot(pairs, ref):
    rng = random.Random(20261218)
    xs = defaultdict(list)
    for _ in range(1000):
        ids = rng.choices(range(len(pairs)), k=len(pairs))
        for k, keys in [
            ("jga", ("jga", "n")),
            ("add", ("addHit", "addPred", "addGold")),
        ]:
            vals = []
            for table in [pairs, ref]:
                hit, *den = [sum(table[i][j] for i in ids) for j in keys]
                vals.append(len(den) * hit / sum(den))
            xs[k].append(vals[0])
            xs[k + "Diff"].append(vals[0] - vals[1])
    return {k: [round(sorted(v)[i], 5) for i in (24, 974)] for k, v in xs.items()}


def main(part):
    if part not in ("development", "validation", "test"):
        raise ValueError(part)
    lock = {
        s: digest(Path(s)) for s in ("bench.py", "extract.py", "dataset/freeze.json")
    }
    if part == "test":
        fixed = json.loads(Path("selection.json").read_bytes())
        if lock != fixed["lock"]:
            raise ValueError("Unfrozen predictor")
    inp = load(part, "inputs")
    raw = {}
    report = {}

    def execute(a, b, oracle=None):
        arm = a + "-" + b
        durations = []
        raw[arm] = {}
        for k, d in inp.items():
            t = time.perf_counter_ns()
            raw[arm][k] = predict(
                d["turns"], a, b, oracle[k]["events"] if oracle else None
            )
            durations.append((time.perf_counter_ns() - t) / 1e6 / len(d["turns"]))
        report[arm] = {
            "medianMs": round(median(durations), 5),
            "p95Ms": round(sorted(durations)[int(0.95 * len(durations)) - 1], 5),
        }

    for a in A:
        for b in B:
            execute(a, b)
    gold = load(part, "labels")
    audit = load(part, "audit")
    for b in B:
        execute("oracle", b, gold)
    groups = {}
    for arm, rows in raw.items():
        scores = {k: score(series, gold[k]) for k, series in rows.items()}
        info, groups[arm] = summarize(scores, audit)
        report[arm].update(info)
    if part == "validation":
        aa = sorted(
            A,
            key=lambda a: tuple(
                report[a + "-B5"]["metrics"][k] for k in ["add", "delta", "jga"]
            ),
            reverse=True,
        )[:2]
        bb = sorted(
            B,
            key=lambda b: (
                sum(report[a + "-" + b]["metrics"]["jga"] for a in aa),
                b == "B5",
            ),
            reverse=True,
        )[:2]
        cross = [a + "-" + b for a in aa for b in bb]
        fixed = {
            "lock": lock,
            "cross": cross,
            "winner": max(
                cross,
                key=lambda x: (
                    report[x]["metrics"]["jga"],
                    report[x]["metrics"]["delta"],
                    x.endswith("B5"),
                ),
            ),
        }
        write("selection.json", fixed)
        print(fixed)
    if part == "test":
        for arm in set(fixed["cross"] + ["H-B5", "A0-B0"]):
            report[arm]["ci"] = boot(groups[arm], groups["A0-B0"])
    write(
        part + ".json",
        {"arms": report, "python": platform.python_version(), "lock": lock},
    )
    payload = json.dumps(raw, sort_keys=True, separators=(",", ":")).encode()
    Path(part + ".json.gz").write_bytes(gzip.compress(payload, mtime=0))
    for arm, v in report.items():
        if arm.endswith("B5") or arm.startswith(("H-", "oracle-")):
            print(arm, *[v["metrics"][k] for k in ["add", "delta", "jga", "condition"]])


if __name__ == "__main__":
    main(sys.argv[1])
