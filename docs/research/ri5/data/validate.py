"""Check UTF-8 manifests, reference eligibility and lexical overlap."""

import hashlib
import itertools
import json
import re
import sys
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parent
hashes = json.loads((root / "freeze.json").read_bytes())
seen = set()
grams = {}
projects = set()
for name in ["dev.jsonl", "validation.jsonl", "test.inputs.jsonl"] + (
    ["test.jsonl"] if len(sys.argv) > 1 else []
):
    data = ((Path(sys.argv[1]) if name == "test.jsonl" else root) / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == hashes[name]
    rows = [json.loads(s) for s in data.decode().splitlines()]
    assert len(rows) == 384
    inputs = [
        {k: r[k] for k in ("project", "lang", "turn", "speaker", "text")} for r in rows
    ]
    if name == "test.inputs.jsonl":
        assert inputs == rows
        blind = inputs
    if name == "test.jsonl":
        assert inputs == blind
    else:
        ids = {r["project"] for r in rows}
        assert len(ids) == 3 and not projects.intersection(ids)
        projects.update(ids)
        strings = {r["text"].casefold() for r in rows}
        assert not seen.intersection(strings)
        seen.update(strings)
        grams[name] = set()
        for s in strings:
            words = re.findall(r"[^\W\d_]+", s)
            grams[name].add(frozenset(itertools.pairwise(words)))
    counts = Counter()
    for i, r in enumerate(rows):
        assert r["turn"] == i % 128 + 1
        if i % 128 == 0:
            live = {}
            seq = rows[i : i + 128]
            assert len({x["project"] for x in seq}) == 1
            assert 2 <= len({x["speaker"] for x in seq}) <= 5
        assert "\ufffd" not in r["text"]
        if "ops" not in r:
            continue
        assert r["ops"] == [x["op"] for x in r["events"]]
        counts.update(r["ops"])
        for e in r["events"]:
            op, key = e["op"], e["target"]
            if op in {"NOOP", "CLARIFY"}:
                assert key is None
                continue
            if op == "ADD":
                assert (
                    key == f"r{r['turn']}"
                    and e["owner"] == r["speaker"]
                    and e["revision"] == 1
                )
                assert all(
                    e[field] in r["text"] for field in ("condition", "action", "object")
                )
                live[key] = e
                continue
            assert key in live
            prev = live[key]
            assert prev["object"] in r["text"]
            if op in {"UPDATE", "REVOKE"}:
                assert prev["owner"] == r["speaker"]
            if op == "UPDATE":
                assert all(
                    prev[field] == e[field]
                    for field in ["owner", "action", "object", "polarity"]
                )
                assert (
                    e["revision"] == prev["revision"] + 1
                    and prev["condition"] != e["condition"]
                )
                assert e["condition"] in r["text"]
                assert e["dependency"] is None or e["dependency"] in live
                live[key] = e
            if op == "REVOKE":
                del live[key]
    if name != "test.jsonl":
        print(name, len(strings), dict(counts))
for idx, (name, a) in enumerate(grams.items()):
    for other, b in list(grams.items())[:idx]:
        print(
            name,
            other,
            "max normalized bigram Jaccard",
            max(len(x & y) / len(x | y) for x in a for y in b if x | y),
        )
