"""No network, no training. Replay pinned development traces only."""

import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RI4 = HERE.parents[1] / "ri4"


def summary(rows):
    return dict(
        n=len(rows),
        max_output=max(x["output"] for x in rows),
        max_input=max(x["input"] for x in rows),
        **{k: sum(x[k] for x in rows) for k in rows[0] if type(rows[0][k]) is bool},
        by_gold=dict(Counter(x["gold"] for x in rows)),
        first_ops=dict(Counter(x["first"] for x in rows)),
    )


def run():
    sys.path.insert(0, str(RI4))
    import score

    engine = score.engine
    byarm = {}
    seen = defaultdict(list)
    gold = score.rows("dev")
    sources = {}
    for file in sorted(Path("runs").glob("dev-*.json")):
        data = score.read(file)
        arm = data["mode"]
        sources[file.name] = score.digest(file)
        assert (
            data["part"] == "dev"
            and data["config"]["max_output"] == 240
            and not data["config"]["thinking"]
        )
        rows = byarm[arm] = []
        for j, d in enumerate(gold):
            trace = data["rows"][str(j)]
            score.extra(d, trace, arm)
            s = {}
            for i, (t, r) in enumerate(zip(d["turns"], trace, strict=True)):
                call = r["calls"][0]
                raw = call["raw"]
                assert raw.startswith("[")
                json_ok = True
                try:
                    obj = json.loads(raw)
                except ValueError:
                    json_ok = False
                    obj = None
                first = obj[0] if isinstance(obj, list) and obj else None
                names = engine.c.CODES
                if arm in engine.NAMED:
                    op = first if first in names else "INVALID"
                else:
                    op = (
                        names[first]
                        if type(first) is int and 0 <= first < len(names)
                        else "INVALID"
                    )
                decoded = engine.decode(raw, s, arm)
                edit = t["op"] in ("UPDATE", "REPLACE")
                row = {
                    "arm": arm,
                    "project": j,
                    "turn": i,
                    "sha": call["prompt_sha"],
                    "prior": json.dumps(s, sort_keys=True),
                    "gold": t["op"],
                    "first": op,
                    "input": call["input"],
                    "output": call["output"],
                    "at_cap": call["output"] == 240,
                    "json_ok": json_ok,
                    "nested": raw.startswith("[["),
                    "first_ok": op != "INVALID",
                    "add": op == "ADD",
                    "correct": op == t["op"],
                    "edit": edit,
                    "edit_add": edit and op == "ADD",
                    "edit_correct": edit and op == t["op"],
                    "decoded": bool(decoded),
                    "valid_post_route": r["valid"],
                    "raw": raw,
                }
                rows.append(row)
                seen[row["sha"]].append(row)
                s = score.step(s, t, i, r["event"])
    assert set(byarm) == set(engine.ARMS)
    pairs = {}
    for a, b in [("B0", "C0"), ("B2", "C2")]:
        same = [
            (x, y)
            for x, y in zip(byarm[a], byarm[b], strict=True)
            if x["prior"] == y["prior"]
        ]
        pairs[a + b] = {k: summary([p[i] for p in same]) for i, k in enumerate((a, b))}
    result = {
        "source_sha256": sources,
        "byarm": {a: summary(xs) for a, xs in byarm.items()},
        "equal_prior": pairs,
        "unique": summary([v[0] for v in seen.values()]),
        "divergent": sum(len({x["raw"] for x in v}) > 1 for v in seen.values()),
    }
    (HERE / "audit.json").write_bytes((json.dumps(result, indent=2) + "\n").encode())
    print(result["unique"], result["divergent"])
    for arm, stats in result["byarm"].items():
        print(
            arm,
            *[
                stats[k]
                for k in (
                    "json_ok",
                    "nested",
                    "first_ok",
                    "add",
                    "correct",
                    "edit_add",
                    "edit_correct",
                    "decoded",
                    "valid_post_route",
                    "max_output",
                )
            ],
        )
    print(result["equal_prior"])


if __name__ == "__main__":
    start = Path.cwd()
    try:
        os.chdir(RI4)
        run()
    finally:
        os.chdir(start)
