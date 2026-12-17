"""Challenge the inventory on missing signed cues, edits and a long history."""

import hashlib
import json
from collections import Counter

from scripts.ri.baseline import baseline
from scripts.ri.dataset import ROOT, save
from scripts.ri.inventory import coverage, inventory
from scripts.ri.scoring import norm


def run():
    raw = (ROOT / "discourse.json").read_bytes().replace(b"\r\n", b"\n")
    if (
        hashlib.sha256(raw).hexdigest()
        != "574727fbfb8e3042f854469b16087b984788733964164766305def3083cabb4b"
    ):
        raise ValueError("Challenge drift")
    result = {}
    for name, method in [
        ("AD0", lambda c: baseline(c, "AD0")),
        ("AD1", lambda c: baseline(c, "AD1")),
        ("AD4", lambda c: baseline(c, "AD4")),
        ("AD6", inventory),
    ]:
        counts = Counter()
        rows = {}
        for key, messages, expected in json.loads(raw):
            c = dict(id=key, messages=messages, clauses={}, version=1)
            candidates = method(c)
            gold = Counter(map(norm, expected))
            pred = Counter(norm(x["text"]) for x in candidates)
            errors = coverage(c, candidates, inventory(c, signed=False)) if name == "AD6" else None
            rows[key] = dict(
                predictions=[a["text"] for a in candidates],
                missing=list((gold - pred).elements()),
                extra=list((pred - gold).elements()),
                coverageFlags=errors,
            )
            counts.update(
                expected=gold.total(),
                predicted=pred.total(),
                matches=(gold & pred).total(),
                correct=int(gold == pred),
                missedByChecker=int(errors == [] and gold != pred),
            )
        result[name] = dict(
            counts=counts,
            cases=rows,
            f1=2 * counts["matches"] / (counts["expected"] + counts["predicted"]),
        )
    return result


if __name__ == "__main__":
    results = run()
    save("runs/discourse.json", results)
    for k, v in results.items():
        print(k, v["counts"], v["f1"])
