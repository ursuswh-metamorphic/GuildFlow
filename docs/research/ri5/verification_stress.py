"""Post-hoc offline diagnostics. Never supplement missing live coverage."""

import json
from pathlib import Path

from score_causal import evaluate as replay
from score_verification import proposals, read
from verify_guard import bind, eligible
from verify_live import contexts


def stress():
    previous = {
        ("old", r["script"] - 1, r["turn"] - 1): r["proposal"][:3]
        for r in replay(read("causal"))
        if r["group"] == "natural"
    }
    results = []
    for step in range(4):
        for identity, c in contexts(step):
            if identity not in previous:
                continue
            # D5.2 emitted no quotes. Supply the full turn equally to both arms.
            text = c["current"][1]
            prior = previous[identity]
            control, *negatives = proposals(identity, c)
            for kind, good, p in negatives:
                if good:
                    continue
                correlated = bind(c, [*p["event"], text])
                archived = bind(c, [*prior, text])
                results.append(
                    {
                        "id": identity,
                        "kind": kind,
                        "archived_event": prior,
                        "control_pass": eligible(c, control[2], archived),
                        "archived_bad_pass": eligible(c, p, archived),
                        "correlated_bad_pass": eligible(c, p, correlated),
                    }
                )
    return results


if __name__ == "__main__":
    rows = stress()
    print(
        len(rows), {f: sum(r[f] for r in rows) for f in rows[0] if f.endswith("_pass")}
    )
    Path("verification_stress.json").write_bytes(
        (json.dumps(rows, indent=1) + "\n").encode()
    )
