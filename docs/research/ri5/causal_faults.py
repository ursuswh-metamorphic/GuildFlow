"""Counterfactual reducer ablation. No external model, no mutations to the original data."""

import json
from pathlib import Path

from causal import initial, scripts, transition


def probe():
    labels = json.loads(Path("causal_gold.json").read_bytes())
    out = []
    for i, c in enumerate(scripts()):
        state = initial(c)
        for t in range(4):
            p = {"original": initial(c), "current": c[5 + t], "memory": state}
            parts = labels[i][t].split(" ", 2)
            valid = parts + [""] * (5 - len(parts))
            bad = None
            if valid[0] == "NOOP":
                bad = ["CONFIRM", "B" if i == 2 else "A", "", "", ""]
            if valid[0] == "CLARIFY":
                bad = ["CONFIRM", "A", "", "", ""]
            if valid[0] == "UPDATE":
                bad = ["UPDATE", "B" if valid[1] == "A" else "A", valid[2], "", ""]
            if bad:
                new, ok = transition(p, bad)
                out.append(
                    {
                        "script": i + 1,
                        "turn": t + 1,
                        "gold": valid,
                        "substitution": bad,
                        "accepted": ok,
                        "changed": state != new,
                    }
                )
            state, ok = transition(p, valid)
            if not ok:
                raise ValueError("unsupported gold")
    return out


if __name__ == "__main__":
    results = probe()
    print(
        len(results),
        sum(r["accepted"] for r in results),
        sum(r["changed"] for r in results),
    )
    Path("causal_faults.json").write_bytes(
        (json.dumps(results, ensure_ascii=False, indent=1) + "\n").encode()
    )
