"""Fixed proposal stream, dev only, not a candidate for model selection."""

from alternative.probe import propose
from score import Path, dump, ev, read, rows, step, valid


def run():
    docs = rows("dev")
    report = {}
    for p in sorted(Path("runs").glob("dev-*.json")):
        r = read(p)
        results = {}
        for policy in ("off", "invalid", "override"):
            sums = []
            replaced = 0
            for i, d in enumerate(docs):
                live = {}
                trace = []
                for j, (row, g) in enumerate(
                    zip(r["rows"][str(i)], d["turns"], strict=True)
                ):
                    t = {k: g[k] for k in ("speaker", "text")}
                    e = row["event"]
                    if policy == "override" or (
                        policy == "invalid" and not valid(live, t, j, e)
                    ):
                        patch = propose(live, t, "owner_action")
                        if valid(live, t, j, patch):
                            e = patch
                            replaced += 1
                    trace.append({"event": e})
                    live = step(live, t, j, e)
                sums.append(ev.count(trace, d, "selective")[0])
            results[policy] = {
                "replaced": replaced,
                "metrics": ev.summarize(ev.aggregate(sums)),
            }
        report[r["mode"]] = results
        print(
            r["mode"],
            [
                (v["replaced"], v["metrics"]["correction"], v["metrics"]["jga"])
                for v in results.values()
            ],
        )
    dump("results/dev-router.json", report)


if __name__ == "__main__":
    run()
