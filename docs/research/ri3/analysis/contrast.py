"""Post-hoc safety intervention, not an independent efficacy estimate."""

import json
from collections import Counter

from memory_eval import BASE, SOURCE, rank

cases = json.loads(SOURCE.read_bytes())
conflicts = json.loads((BASE / "memory_conflicts.json").read_bytes())
rows = []
for i, d in enumerate(cases):
    for user, text, edit, gold in d["queries"] + [
        (r["user"], r["text"], True, None)
        for r in conflicts
        if r["thread"] == i and r["arm"] == "E7"
    ]:
        args = (d["history"], d["propositions"], user, text, edit, None)
        masked = rank("E7", *args)[1]
        unmasked = rank("raw", *args)[1]
        contrast = masked if masked == unmasked else None
        rows.append(
            {
                "thread": i,
                "challenge": any(r["text"] == text for r in conflicts),
                "text": text,
                "gold": gold,
                "masked": masked,
                "all": unmasked,
                "contrast": contrast,
            }
        )
counts = Counter()
for r in rows:
    for k in ("masked", "all", "contrast"):
        group = (
            "challenge"
            if r["challenge"]
            else "benign"
            if r["gold"] is not None
            else "null"
        )
        counts[group + "_" + k] += int(r[k] == r["gold"])
print(counts)
(BASE / "contrast.json").write_bytes(
    (json.dumps({"counts": counts, "rows": rows}, indent=2) + "\n").encode()
)
