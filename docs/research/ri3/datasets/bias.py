"""Recreate RI3 dataset diagnostics and verify freeze. No models or service calls."""

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
hashes = {}
seen = set()
speakers = set()
texts = set()
operations = set()
positions = defaultdict(Counter)
summary = {}


def read(name):
    raw = (BASE / name).read_bytes()
    hashes[name] = hashlib.sha256(raw).hexdigest()
    return list(map(json.loads, raw.splitlines()))


for part in ("dev", "val", "test"):
    counts = Counter()
    groups = defaultdict(list)
    role_set = set()
    wording = set()
    structures = set()
    for d, x in zip(
        read(part + ".jsonl"), read("inputs/" + part + ".jsonl"), strict=True
    ):
        assert d["id"] == x["id"] and d["id"] not in seen
        seen.add(d["id"])
        assert x == {
            "id": d["id"],
            "turns": [{k: t[k] for k in ("speaker", "text")} for t in d["turns"]],
        }
        groups[d["pair"]].append(x["turns"])
        structures.add(tuple(t["op"] for t in d["turns"]))
        live = {}
        for i, t in enumerate(d["turns"]):
            op = t["op"]
            role_set.add(t["speaker"])
            wording.add(t["text"].casefold())
            counts["n"] += 1
            counts[op] += 1
            counts["question_as_clarify"] += int(
                t["text"].endswith("?") == (op == "CLARIFY")
            )
            if part == "dev":
                positions[i][op] += 1
            else:
                counts["index_correct"] += int(
                    op
                    == (
                        max(positions[i], key=lambda x: (positions[i][x], x))
                        if positions[i]
                        else "NOOP"
                    )
                )
            target = t["target"]
            assert bool(target) == (op not in ("ADD", "NOOP", "CLARIFY"))
            assert bool(t["items"]) == (op in ("ADD", "UPDATE", "REPLACE"))
            if target:
                assert target in live
                if op in ("WITHDRAW", "UPDATE", "REPLACE"):
                    assert t["speaker"] == live[target][0]
                if op == "WITHDRAW":
                    del live[target]
            for j, item in enumerate(t["items"]):
                for key in ("action", "object", "condition"):
                    assert item[key] in t["text"].lower() or (
                        op == "UPDATE" and live[target][1][key] == item[key]
                    )
                live[target or f"{i}:{j}"] = (t["speaker"], item)
    assert not (speakers & role_set or texts & wording or operations & structures)
    speakers.update(role_set)
    texts.update(wording)
    operations.update(structures)
    if part == "test":
        assert len(groups) == 7
        for a, b in groups.values():
            assert sum(x != y for x, y in zip(a, b, strict=True)) == 1
    summary[part] = dict(counts)
report = {"sha256": hashes, "counts": summary}
path = BASE / "freeze.json"
if "--freeze" in sys.argv:
    with path.open("x", encoding="utf-8", newline="\n") as f:
        print(json.dumps(report, indent=2), file=f)
assert json.loads(path.read_bytes()) == report
print(summary)
