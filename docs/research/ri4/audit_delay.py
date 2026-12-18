"""Recompute the final-message intervention separately from the locked screen."""

from score import digest, dump, engine, read, rows


def audit():
    from delay import context, evaluate

    docs = rows("dev")
    logs = read("runs/delay.json")
    prefix = read("runs/dev-B2.json")
    totals = {"calls": 0, "tokensIn": 0, "tokensOut": 0, "seconds": 0}
    batches = {}
    assert len(logs) == 20
    leading = {}
    present = 0
    for key, row in logs.items():
        n, view = key.split("-")
        batch = []
        for i, d in enumerate(docs):
            plain = {
                "turns": [{k: t[k] for k in ("speaker", "text")} for t in d["turns"]]
            }
            batch.append(context(plain, prefix["rows"][str(i)], int(n), view))
        if key == "8-flat":
            present = sum(
                d["turns"][-1]["target"] in q["LIVE"]
                for d, q in zip(docs, batch, strict=True)
            )
        if "reuse" in row:
            assert batches[row["reuse"]] == batch
        else:
            assert len(row["calls"]) == 6 and all(
                c["batch_n"] == 6 for c in row["calls"]
            )
            for call in row["calls"]:
                prefix_code = call["raw"][:2]
                leading[prefix_code] = leading.get(prefix_code, 0) + 1
            totals["calls"] += 6
            totals["seconds"] += row["calls"][0]["batch_s"]
            totals["tokensIn"] += sum(c["input"] for c in row["calls"])
            totals["tokensOut"] += sum(c["output"] for c in row["calls"])
            assert all(c["input"] + 240 <= 3072 for c in row["calls"])
        batches[key] = batch
    report = {
        "generator": digest("delay.py"),
        "runs": digest("runs/delay.json"),
        "prefix": digest("runs/dev-B2.json"),
        "model": engine.m.CONFIG,
        "env": prefix["env"],
        "totals": totals,
        "leading": leading,
        "liveTargets": present,
        "order": ["event", "state", "target"],
        "scores": evaluate("runs", docs),
    }
    dump("results/delay.json", report)
    print(totals, report["scores"])


if __name__ == "__main__":
    audit()
