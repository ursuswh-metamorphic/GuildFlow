"""Execute from ri6. Replay only D5.2/D5.3 intersections. No dispatch."""

import json
import os
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ri5"))
from score_causal import evaluate as causal
from score_verification import evaluate, read
from verify_live import contexts

from sv_eval import OLD, verdict


def intersect():
    original = Path.cwd()
    try:
        os.chdir(OLD)
        preds = {
            ("old", r["script"] - 1, r["turn"] - 1): r["proposal"][:3]
            for r in causal(read("causal"))
            if r["group"] == "natural"
        }
        contexts_by_id = dict(p for step in range(3) for p in contexts(step))
        rows = []
        for r in evaluate(read("verification")):
            i = tuple(r["id"])
            if i not in preds:
                continue
            event = preds[i] if r["good"] else r["event"]
            if r["good"] and event != r["event"]:
                raise ValueError("archived proposal changed")
            c = contexts_by_id[i]
            assert c["current"][1].find(r["answer"][3]) >= 0
            combined = (
                verdict(c, event, "none", "joint", r["answer"][:3])
                if r["guard"]
                else "reject"
            )
            rows.append(
                {
                    "id": i,
                    "control": r["good"],
                    "event": event,
                    "reading": r["answer"],
                    "base": r["guard"],
                    "combined": combined,
                }
            )
        return rows
    finally:
        os.chdir(original)


if __name__ == "__main__":
    data = intersect()
    print(Counter((r["control"], r["base"], r["combined"]) for r in data))
    Path("intersection.json").write_bytes(
        (json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode()
    )
