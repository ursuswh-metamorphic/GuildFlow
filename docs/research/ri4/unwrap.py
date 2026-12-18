"""Strict, one-wrapper recovery, no replacement of IDs or slot values. Dev only."""

import json
from collections import Counter

from score import dump, engine, ev, read, rows, step, valid


def probe(mode):
    docs = rows("dev")
    raw = read("runs/dev-" + mode + ".json")
    sums = []
    counts = Counter()
    for i, d in enumerate(docs):
        live = {}
        out = []
        for j, (g, r) in enumerate(zip(d["turns"], raw["rows"][str(i)], strict=True)):
            t = {k: g[k] for k in ("speaker", "text")}
            source = r["calls"][0]["raw"]
            try:
                seq = json.loads(source, object_pairs_hook=engine.unique)
                if type(seq) == list and len(seq) == 1 and type(seq[0]) == list:
                    source = json.dumps(seq[0])
                    counts["single_wrapper"] += 1
            except (ValueError, RecursionError):
                counts["not_json"] += 1
            proposal = engine.decode(source, live, mode)
            counts["decoded"] += bool(proposal)
            counts["valid"] += valid(live, t, j, proposal)
            if g["op"] == "UPDATE":
                counts["update_recognized"] += proposal.get("op") == "UPDATE"
            live = step(live, t, j, proposal)
            out.append({"event": proposal})
        sums.append(ev.count(out, d, "selective")[0])
    metrics = ev.summarize(ev.aggregate(sums))
    print(mode, dict(counts), metrics["f1"], metrics["jga"], metrics["correction"])
    return {"counts": counts, "metrics": metrics}


if __name__ == "__main__":
    dump("results/dev-unwrap.json", {m: probe(m) for m in ["C0", "C2"]})
