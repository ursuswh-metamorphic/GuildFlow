"""Synthetic observed-prefix retrieval. No live updates."""

import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path


# row = identity, actor, cue words, effective tick, active
def prefix(n):
    rows = [
        ("a", "A", "red folder", 1, True),
        ("b", "B", "green folder", 2, True),
        ("c", "A", "blue inbox", 3, True),
        ("d", "A", "white ledger", 4, True),
        ("a", "A", "violet archive", 5, True),
        ("c", "A", "blue inbox", 6, False),
        ("d", "A", "white ledger", 200, False),  # known but not yet effective
        ("e", "A", "amber invoice", 8, True),
    ]
    for i in range(9, n + 1):
        k = (i - 9) // 3
        rows.append(
            (
                f"z{k}",
                "AB"[k % 2],
                f"folder invoice draft{k}"
                if i % 3 == 0
                else f"folder receipt signed{k}",
                i,
                i % 3 != 2,
            )
        )
    return rows


# retrieval intent already supplied, ambiguous/withdrawn/foreign => review
QUERIES = {
    "red folder": "a",
    "violet archive": "a",
    "white ledger": "d",
    "amber invoice": "e",
    "green folder": None,
    "blue inbox": None,
    "black folder": None,
    "folder": None,
    "invoice": "e",
    "unseen": None,
    "violet ledger": None,
}
ARMS = ["flat", "temporal", "owner", "event", "graph", "broken", "recent", "hybrid"]


def predict(events, cut, arm, cues):
    roots = {}
    prior = {}
    keys = defaultdict(set)
    for j, row in enumerate(events):
        key, actor, text, tick, _active = row
        if tick > cut and arm != "flat":
            continue
        if arm == "recent" and j < len(events) - 2:
            continue
        if arm == "owner" and actor != "A":
            continue
        assert key not in roots or events[roots[key]][3] < tick
        if key in roots and arm != "broken":
            prior[j] = roots[key]
        roots[key] = j
        if arm in {"event", "hybrid", "owner"}:
            keys[key].update(text.split())
    for key, j in roots.items():
        keys[key].update(events[j][2].split())
        if arm in {"graph", "broken"}:
            while j in prior:
                j = prior[j]
                keys[key].update(events[j][2].split())
    scores = {k: len(v & set(cues.split())) for k, v in keys.items()}
    best = max(scores.values(), default=0)
    ids = [k for k, v in scores.items() if v == best]
    if not best or len(ids) != 1 or (arm == "hybrid" and best != len(cues.split())):
        return None
    key = ids[0]
    row = events[roots[key]]
    return key if row[1] == "A" and row[4] else None


def main():
    raw = []
    summary = {}
    for n in [8, 16, 32, 64, 128]:
        rows = prefix(n)
        summary[n] = {}
        for arm in ARMS:
            good = bad = correct = 0
            for q, label in QUERIES.items():
                gold = None if q == "invoice" and n > 8 else label
                pred = predict(rows, n, arm, q)
                correct += pred == gold
                good += gold is not None and pred == gold
                bad += gold is None and pred is not None
                raw.append([n, arm, q, gold, pred])
            summary[n][arm] = [correct, good, bad]
    assert all(
        r[3] == s[3] and r[4] == s[4]
        for r, s in zip(
            [r for r in raw if r[1] == "event"],
            [r for r in raw if r[1] == "graph"],
            strict=True,
        )
    )
    base = Path(__file__).parent
    lock = sha256((base / "protocol.md").read_text().encode()).hexdigest()
    (base / "results.json").write_text(
        json.dumps({"protocol_lf": lock, "summary": summary, "raw": raw}, indent=1)
        + "\n",
        encoding="utf8",
        newline="\n",
    )
    print(summary)


if __name__ == "__main__":
    main()
