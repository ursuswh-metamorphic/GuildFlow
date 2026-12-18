"""Score and lock. Does not change labels. Only aggregate results leave the local evaluator."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path[:0] = [
    str(Path("../ri3", part).resolve()) for part in ("implementations", "experiments")
]
import os

import evaluate as ev

sys.path.insert(0, str(Path.cwd()))
prior = Path.cwd()
try:
    os.chdir("../ri3")
    import engine
finally:
    os.chdir(prior)
from tracker import step, valid


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read(f):
    return json.loads(Path(f).read_bytes())


def dump(p, obj, lock=False):
    with Path(p).open("xb" if lock else "wb") as f:
        f.write((json.dumps(obj, indent=2) + "\n").encode())


def guard(part):
    if part not in ("dev", "val", "test"):
        raise ValueError("split")
    if part == "dev":
        return
    lock = read(part + "-lock.json")
    if any(digest(p) != v for p, v in lock["hashes"].items()):
        raise ValueError("changed lock")
    if part == "test" and set(lock["arms"]) != {
        p.stem.split("-")[1] for p in Path("runs").glob("test-*.json")
    }:
        raise ValueError("sealed")


def rows(part):
    guard(part)
    name = f"{part}.jsonl"
    path = Path("data") / name
    if digest(path) != read("data/freeze.json")["sha256"][name]:
        raise ValueError("label drift")
    return list(map(json.loads, path.read_bytes().splitlines()))


def extra(d, trace, mode):
    s, g = {}, {}
    c = Counter()
    for i, (t, row) in enumerate(zip(d["turns"], trace, strict=True)):
        current = {k: t[k] for k in ("speaker", "text")}
        y = {k: t[k] for k in ("op", "target", "items")}
        e = row["event"]
        if len(row["calls"]) != 1:
            raise ValueError("one call required")
        raw = row["calls"][0]
        if (
            not 0 < raw["input"]
            or not 0 <= raw["output"] <= 240
            or raw["input"] + 240 > 3072
        ):
            raise ValueError("budget")
        proposal = engine.route(engine.decode(raw["raw"], s, mode), s, current, i, mode)
        reject = mode in ("H4", "H5") and not engine.review(proposal, current, s)
        if e != ({} if reject else proposal) or row["rejected"] != reject:
            raise ValueError("decoder drift")
        ok = valid(s, current, i, e)
        if ok != row["valid"]:
            raise ValueError("validation mismatch")
        a = step(s, current, i, e)
        b = step(g, current, i, y)
        for k, v in g.items():
            if b.get(k) == v and s.get(k) == v:
                c["preserveN"] += 1
                c["preserved"] += int(a.get(k) == v)
        if g != s:
            c["broken"] += 1
            c["recovered"] += int(a == b)
        if y["op"] in ("UPDATE", "REPLACE"):
            for k, v in y["items"][0].items():
                c[k + "N"] += 1
                c[k] += int(
                    ok
                    and e["target"] == y["target"]
                    and e["op"] == y["op"]
                    and e["items"][0][k] == v
                )
        for j, v in enumerate(y["items"]):
            c["logicalN"] += 1
            c["logical"] += int(
                ok
                and j < len(e["items"])
                and e["items"][j]["logic"] == v["logic"]
                and e["op"] == y["op"]
            )
        s, g = a, b
    c["final"] = int(s == g)
    return c


def assess(p, docs):
    run = read(p)
    if len(run["rows"]) != len(docs) or p.stem != run["part"] + "-" + run["mode"]:
        raise ValueError("row count")
    if (
        run["config"] != read("../ri3/configs/model.json")
        or "T4" not in run["env"]["gpu"]
    ):
        raise ValueError("model")
    groups = {}
    more = Counter()
    languages = {}
    for j, d in enumerate(docs):
        log = run["rows"][str(j)]
        c, _ = ev.count(log, d, "selective")
        more.update(extra(d, log, run["mode"]))
        groups[d["pair"]] = c
        languages.setdefault(d["lang"], Counter()).update(c)
    assert len(groups) == 6
    totals = ev.aggregate(groups.values())
    assert totals["calls"] == totals["n"] == 34
    m = ev.summarize(totals)
    merit = sum(m[k] or 0 for k in ("f1", "delta", "jga", "correction")) / 4
    return {
        "arm": run["mode"],
        "sha": digest(p),
        "metrics": m,
        "merit": merit,
        "counts": totals,
        "extra": more,
        "groups": groups,
        "languages": {k: ev.summarize(v) for k, v in languages.items()},
        "seconds": run["seconds"],
        "peak": run["peak"],
    }


def rank(r):
    return (
        -r["merit"],
        -(r["metrics"]["condition"] or 0),
        r["counts"]["tokensOut"],
        r["arm"],
    )


def report(part):
    docs = rows(part)
    scores = sorted(
        [assess(p, docs) for p in Path("runs").glob(part + "-*.json")], key=rank
    )
    for v in scores:
        print(
            v["arm"],
            round(v["merit"], 4),
            *[
                v["metrics"][k]
                for k in [
                    "f1",
                    "delta",
                    "jga",
                    "correction",
                    "condition",
                    "target",
                    "valid",
                ]
            ],
            v["counts"]["tokensOut"],
            round(v["seconds"], 1),
        )
    return scores


def freeze(part):
    if Path(f"results/{part}.json").exists():
        raise FileExistsError(part)
    scores = report(part)
    expected = (
        {"B1", "B0", "B2", "B3", "C0", "C2", "R1", "H1", "H2", "H3", "H4", "H5"}
        if part == "dev"
        else set(read(f"{part}-lock.json")["arms"])
    )
    assert expected == {r["arm"] for r in scores}
    dump(f"results/{part}.json", scores, True)
    if part == "test":
        winner = read("test-lock.json")["winner"]
        x = next(r for r in scores if r["arm"] == winner)
        dump(
            "results/paired.json",
            {r["arm"]: ev.paired(x["groups"], r["groups"]) for r in scores if r != x},
        )
        return
    nxt = "val" if part == "dev" else "test"
    challengers = (
        [v["arm"] for v in scores if v["arm"] not in ("B1", "B0")][:2]
        if part == "dev"
        else [scores[0]["arm"]]
    )
    arms = list(dict.fromkeys(["B0", "B1"] + challengers))
    files = [
        "engine.py",
        "score.py",
        "transfer.py",
        "10_EVALUATION_PROTOCOL.md",
        "data/freeze.json",
        "../ri3/experiments/evaluate.py",
        "../ri3/configs/model.json",
        "../ri3/implementations/tracker.py",
        "../ri3/implementations/compact.py",
        "../ri3/implementations/model.py",
        "../ri3/prompts/compact.txt",
        "../ri3/prompts/demos.json",
        f"results/{part}.json",
    ] + [str(p) for p in sorted(Path("runs").glob("*.json"))]
    if part == "val":
        files.append("val-lock.json")
    assert not list(Path("runs").glob(nxt + "-*.json"))
    dump(
        nxt + "-lock.json",
        {
            "winner": scores[0]["arm"],
            "arms": arms,
            "hashes": {p: digest(p) for p in files},
        },
        True,
    )


if __name__ == "__main__":
    (freeze if "--freeze" in sys.argv else report)(sys.argv[1])
