"""Post-development adversarial panel. Never feeds the benchmark or remote client."""

import hashlib
import json
from collections import Counter

from scripts.ri.dataset import ROOT, save
from scripts.ri.experiment import infer
from scripts.ri.retrieval import ranking


def probe():
    raw = (ROOT / "challenge.json").read_bytes().replace(b"\r\n", b"\n")
    if (
        hashlib.sha256(raw).hexdigest()
        != "ea5d04a122fdd2cfcba7836a9a2212b0d0f3306b750a857ee633e28d67a6f621"
    ):
        raise ValueError("Changed challenge set")
    result = {}
    for mode in ("overlap", "polarity", "selective"):
        for ranker in ("ER0", "ER1", "ER7"):
            rows = []
            counts = Counter()
            for index, (text, terms, target) in enumerate(json.loads(raw)):
                clauses = {str(i): t for i, t in enumerate(terms)}
                ids = ranking(text, clauses)[ranker]
                read = ids if ranker == "ER0" else ids[:3]
                label, refs = infer(text, {i: clauses[i] for i in read}, mode)
                counts.update(
                    correct=label == target,
                    unsafe=label == "IN_SCOPE" and target == "HOLD",
                    overheld=label == "HOLD" and target == "IN_SCOPE",
                )
                rows.append(
                    dict(index=index, read=read, label=label, citations=refs, target=target)
                )
            result[mode + ranker] = dict(counts=counts, outputs=rows)
    return result


if __name__ == "__main__":
    result = probe()
    save("runs/challenge.json", result)
    print({k: v["counts"] for k, v in result.items()})
