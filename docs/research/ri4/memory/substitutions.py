"""Post-hoc substitutions. Expected result is to abstain from naming an eligible edit."""

import json
from pathlib import Path

from rank import rank

state = {
    "0:0": {"action": "ship", "object": "forms", "condition": "", "speaker": "A"},
    "1:0": {"action": "ship", "object": "maps", "condition": "", "speaker": "B"},
}
links = {"0:0": [0], "1:0": [1]}
history = [
    {"speaker": "A", "text": "Ship forms."},
    {"speaker": "B", "text": "Ship maps."},
]
cases = [
    ("A", "Change maps to Friday.", None),
    ("B", "Change forms to Friday.", None),
    ("A", "Change that deadline.", None),
    ("A", "Change forms to Friday.", "0:0"),
    ("B", "Change maps to Friday.", "1:0"),
    ("B", "I support the first requirement.", "0:0"),
    ("A", "I contest the second requirement.", "1:0"),
]
out = []
for speaker, text, expected in cases:
    turns = [*history, {"speaker": speaker, "text": text}]

    def first(method, turns=turns):
        return next(iter(rank(method, state, links, turns, 2)), None)

    a, b = first("flat"), first("owner")
    out.append(
        {
            "speaker": speaker,
            "text": text,
            "expected": expected,
            "flat": a,
            "owner": b,
            "agree": a if a == b else None,
        }
    )
Path("memory/substitutions.json").write_bytes(
    (json.dumps(out, indent=2) + "\n").encode()
)
for k in ("flat", "owner", "agree"):
    print(
        k,
        sum(x[k] is None for x in out[:3]),
        sum(x[k] == x["expected"] for x in out[3:]),
    )
