"""One registry, hashes, paired comparisons, Pareto sets and lock. Run from RI3."""

import json
import sys
from pathlib import Path

sys.path.insert(0, "implementations")
import compact
import model
from evaluate import aggregate, paired, sha, summarize
from tracker import step, valid


def put(name, obj):
    Path(name).write_bytes(
        (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode()
    )


def read(path):
    return json.loads(Path(path).read_bytes())


def merit(r):
    return sum(r["metrics"][k] or 0 for k in ["f1", "jga", "delta"]) / 3


def check(run):
    data = list(
        map(
            json.loads,
            Path(f"datasets/inputs/{run['part']}.jsonl").read_bytes().splitlines(),
        )
    )
    if run["config"] != model.CONFIG:
        raise ValueError("wrong parameters")
    add = hit = total = 0
    for j, d in enumerate(data):
        state = {}
        for i, (t, r) in enumerate(zip(d["turns"], run["rows"][str(j)], strict=True)):
            raw = r["calls"][-1]["raw"]
            if run["mode"] in {
                "direct",
                "current",
                "select",
                "resolve",
                "decompose",
                "hybrid",
                "few",
                "retrieve",
                "prefix",
                "full",
                "verify",
                "memory",
                "recent",
                "joint",
                "constrained",
            }:
                e = model.read(raw)
                if (
                    run["mode"] == "constrained"
                    and e.get("op") != model.OPS[int(r["calls"][0]["raw"])]
                ):
                    e = {}
                if run["mode"] == "full":
                    e = e.get("event", {})
            else:
                e = compact.parse(
                    raw + "]"
                    if run["mode"] in ("gate", "combined") and raw in ("[0", "[1")
                    else raw,
                    run["mode"] in ("flat", "flatref", "flatdemo", "flatatom"),
                )
                if run["mode"] in ("gate", "combined"):
                    code = (
                        r["calls"][-2]["raw"]
                        if len(r["calls"]) > 1 and r["calls"][-2]["raw"].startswith("[")
                        else raw
                    )
                    if (
                        not code.startswith("[")
                        or e.get("op") != compact.CODES[int(code[1])]
                    ):
                        e = {}
            if e != r["event"] or valid(state, t, i, e) != r["valid"]:
                raise ValueError((j, i, "prediction drift"))
            state = step(state, t, i, e)
            total += 1
            hit += int(bool(e))
            add += int(isinstance(e, dict) and e.get("op") == "ADD")
    return {"decoded": hit, "addProposals": add, "turns": total}


def main(lock=False):
    index = {}
    for p in sorted(Path("predictions").glob("*.json")):
        run = read(p)
        q = Path("results") / p.name
        scored = read(q)
        part = run["part"]
        mode = run["mode"]
        counts = scored["selective"]["counts"]
        if (
            sha(p) != scored["predictions"]
            or sha("experiments/evaluate.py") != scored["scorer"]
            or sha(f"datasets/{part}.jsonl") != scored["data"]
        ):
            raise ValueError(p)
        entry = {
            "prediction": p.as_posix(),
            "sha256": sha(p),
            "result": q.as_posix(),
            "resultSha": sha(q),
            "metrics": scored["selective"]["metrics"],
            "n": counts["n"],
            "seconds": run["seconds"],
            "part": part,
            "mode": mode,
            "gpu": "env" in run,
        }
        if entry["gpu"]:
            entry.update(
                check(run),
                peak_bytes=run["peak_bytes"],
                calls=counts["calls"],
                tokensIn=counts["tokensIn"],
                tokensOut=counts["tokensOut"],
                merit=round(merit(entry), 6),
            )
        index[p.stem] = entry
    sources = {
        p.as_posix(): sha(p)
        for directory in [
            "implementations",
            "experiments",
            "prompts",
            "configs",
            "datasets",
        ]
        for p in sorted(Path(directory).rglob("*"))
        if p.is_file()
        and p.suffix in (".py", ".json", ".txt", ".jsonl", ".sh")
        and p.name != "lock.json"
    }
    front = {}
    for part in ["dev", "val", "test"]:
        rows = [e for e in index.values() if e["gpu"] and e["part"] == part]
        front[part] = [
            e["mode"]
            for e in rows
            if not any(
                merit(b) >= merit(e)
                and b["seconds"] <= e["seconds"]
                and (merit(b) > merit(e) or b["seconds"] < e["seconds"])
                for b in rows
            )
        ]
    put(
        "results/registry.json",
        {
            "base": "e03ba2b",
            "protocol": "d1dde03",
            "sources": sources,
            "runs": index,
            "pareto": front,
            "components": {
                p.as_posix(): sha(p)
                for p in sorted(Path("analysis").glob("*"))
                if p.suffix in (".py", ".json")
            },
        },
    )
    if lock:
        if Path("configs/lock.json").exists() or any(
            e["part"] == "test" for e in index.values()
        ):
            raise ValueError("late lock")
        val = [e for e in index.values() if e["part"] == "val" and e["gpu"]]
        val.sort(
            key=lambda r: (merit(r), r["metrics"]["condition"] or 0, -r["tokensOut"]),
            reverse=True,
        )
        winner = val[0]["mode"]
        compare = "direct" if winner != "direct" else val[1]["mode"]
        if not any(e["mode"] == "direct" for e in val):
            raise ValueError
        put(
            "configs/lock.json",
            {
                "sources": sources,
                "validation": [[r["mode"], r["merit"], r["sha256"]] for r in val],
                "chosen": winner,
                "comparison": compare,
            },
        )
        print(winner, compare)
    if len(front["test"]) >= 1 and Path("configs/lock.json").exists():
        frozen = read("configs/lock.json")
        if frozen["sources"] != sources:
            raise ValueError("changed lock")
        names = [frozen[k] for k in ["chosen", "comparison"]]
        if not all(f"test-{name}" in index for name in names):
            return
        x, y = [read(f"results/test-{a}.json")["selective"]["groups"] for a in names]
        loo = {}
        for key in x:
            m = [
                summarize(aggregate(v for g, v in t.items() if g != key))
                for t in (x, y)
            ]
            loo[key] = {k: round(m[0][k] - m[1][k], 5) for k in ("delta", "f1", "jga")}
        put(
            "results/paired.json",
            {"order": names, "bootstrap": paired(x, y), "drop_pair": loo},
        )
    for name, e in index.items():
        if e["gpu"]:
            print(name, e["merit"], round(e["seconds"], 1), e["decoded"], e["n"])


if __name__ == "__main__":
    main("--lock" in sys.argv)
