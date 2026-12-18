"""Local archive analysis. Does not write scores or fit parameters."""

from collections import Counter
from pathlib import Path

from data.policy_audit import sensitivity
from score import assess, digest, dump, engine, guard, rank, read, rows, step


def ablate(docs, r):
    obs = Counter()
    for i, d in enumerate(docs):
        live, edges = {}, {}
        for j, (t, p) in enumerate(zip(d["turns"], r["rows"][str(i)], strict=True)):
            q = {"LAST": t, "earlier": d["turns"][:j], "LIVE": live}
            full = engine.rank(q, edges, True)
            flat = engine.rank(q, {}, False)
            origin = engine.rank(q, {}, True)
            obs.update(
                turns=1, changed_vs_flat=full != flat, changed_vs_origin=full != origin
            )
            if t["target"]:
                key = t["target"]
                idx = int(key.split(":")[0])
                obs.update(
                    refs=1,
                    present=key in live,
                    graph_origin=idx in full,
                    flat_origin=idx in flat,
                )
            if p["valid"] and p["event"]["op"] in ("UPDATE", "REPLACE"):
                edges[p["event"]["target"]] = j
            live = step(live, t, j, p["event"])
    return obs


def row(vals):
    return "| " + " | ".join(str(x) if x is not None else "—" for x in vals) + " |"


def main():
    items = []
    cumulative = Counter()
    registry = {}
    text = [
        "# Complete comparison",
        "",
        "Frozen, exact synthetic measures. Dev screen, validation selection and locked test are separate. Repeated turns are not independent samples. Times are batched generation wall seconds including local decoding on T4. A logical call is one message in one arm.",
        "",
    ]
    for part in ("dev", "val", "test"):
        if not Path(f"results/{part}.json").exists():
            continue
        guard(part)
        points = read(f"results/{part}.json")
        registry[part] = {}
        table = [
            "Arm",
            "Item F1",
            "Delta F1",
            "JGA",
            "Edit",
            "Cond.",
            "Target",
            "Valid",
            "Mean",
            "Tokens in/out",
            "Time s",
            "Peak GiB",
        ]
        text += ["## " + part, "", row(table), row(["---"] * len(table))]
        docs = rows(part) if Path(f"data/{part}.jsonl").exists() else None
        if docs is not None:
            assert points == sorted(
                [assess(p, docs) for p in Path("runs").glob(part + "-*.json")], key=rank
            )
        for pt in points:
            arm = pt["arm"]
            m = pt["metrics"]
            c = pt["counts"]
            p = Path(f"runs/{part}-{arm}.json")
            raw = read(p)
            assert pt["sha"] == digest(p)
            details = {
                "path": str(p.as_posix()),
                "sha": pt["sha"],
                "score": digest(f"results/{part}.json"),
                "env": raw["env"],
                "cfg": raw["config"],
            }
            if docs is not None:
                details["retrieval"] = ablate(docs, raw)
                details["policy"] = sensitivity(docs, raw)
            registry[part][arm] = details
            items.append(p)
            cumulative.update(
                seconds=pt["seconds"],
                calls=c["calls"],
                inputs=c["tokensIn"],
                outputs=c["tokensOut"],
            )
            text.append(
                row(
                    [arm]
                    + [
                        m[k]
                        for k in (
                            "f1",
                            "delta",
                            "jga",
                            "correction",
                            "condition",
                            "target",
                            "valid",
                        )
                    ]
                    + [
                        round(pt["merit"], 5),
                        f"{c['tokensIn']}/{c['tokensOut']}",
                        round(pt["seconds"], 2),
                        round(pt["peak"] / 2**30, 3),
                    ]
                )
            )
        front = [
            x["arm"]
            for x in points
            if not any(
                y["merit"] >= x["merit"]
                and y["seconds"] <= x["seconds"]
                and (x["merit"] != y["merit"] or x["seconds"] != y["seconds"])
                for y in points
            )
        ]
        text += [
            "",
            "Nondominated on score and wall time within this split — "
            + ", ".join(front)
            + ".",
            "",
        ]
    registry["totals"] = {**cumulative, "runs": len(items)}
    print(registry["totals"])
    if Path("data/test.jsonl").exists() or "test" not in registry:
        dump("results/registry.json", registry)
        Path("results/comparison.md").write_bytes(
            ("\n".join(text).rstrip() + "\n").encode()
        )


if __name__ == "__main__":
    main()
