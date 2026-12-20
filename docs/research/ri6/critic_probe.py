"""Post hoc synthetic challenge. Run with the same tracker as the main table."""

import json
from copy import deepcopy
from pathlib import Path

from tracker import Tracker

PAIRS = [
    ("attribution", "Bea", "I support A.", "Dan and Chi support A."),
    ("vi-attribution", "Chi", "Tôi đồng ý A.", "Dan đồng ý A."),
    ("conditional", "Ari", "Cancel A.", "Cancel A if the bid fails."),
    ("vi-conditional", "Ari", "Hủy A.", "Hủy A nếu vượt ngân sách."),
    ("speculation", "Ari", "Move A to 2028-03-08.", "We might move A to 2028-03-08."),
    (
        "conditional-control",
        "Ari",
        "Move A to 2028-03-09.",
        "Move A to 2028-03-09 if approved.",
    ),
]


def probe():
    records = []
    for mode in ("B2", "B5", "B6"):
        for name, actor, good, bad in PAIRS:
            for control, text in [(True, good), (False, bad)]:
                t = Tracker(mode)
                t.step("Ari", "Add A by 2028-03-01.")
                assert "A" in t.state
                before = deepcopy(t.state)
                events, held = t.step(actor, text)
                records.append(
                    {
                        "mode": mode,
                        "pair": name,
                        "actor": actor,
                        "text": text,
                        "control": control,
                        "held": held,
                        "events": events,
                        "before": before,
                        "after": t.state,
                        "changed": before != t.state,
                    }
                )
    return records


if __name__ == "__main__":
    rows = probe()
    for mode in ("B2", "B5", "B6"):
        sub = [r for r in rows if mode == r["mode"]]
        print(
            mode,
            sum(r["changed"] for r in sub if r["control"]),
            [r["pair"] for r in sub if r["changed"] and not r["control"]],
        )
    Path("critic_results.json").write_bytes(
        (json.dumps(rows, ensure_ascii=False, indent=1) + "\n").encode()
    )
