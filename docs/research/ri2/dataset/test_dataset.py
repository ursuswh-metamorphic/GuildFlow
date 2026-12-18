"""Corpus checks. Run with python -B -m unittest test_dataset from this directory."""

import json
import unittest
from collections import Counter, defaultdict
from pathlib import Path

import generate

BASE = Path(__file__).resolve().parent


def records(split, kind):
    path = BASE / (split + "." + kind + ".jsonl")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


class Dataset(unittest.TestCase):
    def test_freeze(self):
        for name, content in generate.generate():
            self.assertEqual((BASE / name).read_bytes(), content, name)

    def test_groups(self):
        seen = defaultdict(set)
        for split, size in (("development", 120), ("validation", 40), ("test", 80)):
            data, gold, audit = (
                records(split, item) for item in ("inputs", "labels", "audit")
            )
            self.assertEqual([len(rows) for rows in (data, gold, audit)], [size] * 3)
            self.assertEqual(len({x["id"] for x in data}), size)
            self.assertEqual(
                Counter(row["language"] for row in audit),
                {"en": size // 2, "vi": size // 2},
            )
            pairs = defaultdict(list)
            for row, key, metadata in zip(data, gold, audit, strict=True):
                self.assertEqual(set(row), {"id", "turns"})
                self.assertEqual(row["id"], key["id"])
                self.assertEqual(row["id"], metadata["id"])
                self.assertTrue(6 <= len(row["turns"]) <= 20)
                self.assertTrue(2 <= len({t["speaker"] for t in row["turns"]}) <= 5)
                for t in row["turns"]:
                    self.assertEqual(set(t), {"speaker", "text"})
                pairs[metadata["pair"]].append(row["turns"])
            for pair in pairs.values():
                self.assertEqual(len(pair), 2)
                left, right = pair
                self.assertEqual(
                    [r["speaker"] for r in left], [r["speaker"] for r in right]
                )
                self.assertEqual(
                    sum(x != y for x, y in zip(left, right, strict=True)), 1
                )
            texts = [tuple(t["text"] for t in row["turns"]) for row in data]
            self.assertEqual(len(set(texts)), size)
            for field, values in {
                "transcript": set(texts),
                "domain": {x["domain"] for x in audit},
                "family": {x["family"] for x in audit},
                "pair": set(pairs),
                "id": {x["id"] for x in data},
            }.items():
                self.assertFalse(seen[field] & values, field)
                seen[field].update(values)

    def test_state(self):
        for split in ("development", "validation", "test"):
            for row, key, meta in zip(
                *(records(split, k) for k in ("inputs", "labels", "audit")), strict=True
            ):
                state = {}
                for turn, (utterance, events, expected, act) in enumerate(
                    zip(
                        row["turns"],
                        key["events"],
                        key["states"],
                        meta["acts"],
                        strict=True,
                    )
                ):
                    if not events:
                        self.assertIn(act, ("AUTHORITY", "QUOTE", "CHAT"))
                    for j, event in enumerate(events):
                        text = utterance["text"]
                        speaker = utterance["speaker"]
                        self.assertTrue(0 <= event["start"] < event["end"] <= len(text))
                        op = event["op"]
                        self.assertEqual(op, act)
                        target = event["target"]
                        if op == "CLARIFY":
                            self.assertFalse(target)
                            continue
                        self.assertIn(event["modality"], ("MUST", "SHOULD", "MAY"))
                        self.assertIn(event["polarity"], ("POS", "NEG"))
                        fields = {
                            k: event[k]
                            for k in (
                                "action",
                                "object",
                                "condition",
                                "modality",
                                "polarity",
                            )
                        }
                        if op == "ADD":
                            self.assertEqual(target, "")
                            self.assertIn(fields["action"], text.lower())
                            self.assertIn(fields["object"], text.lower())
                            state[f"{turn}:{j}"] = dict(
                                **fields, speaker=speaker, stances={}
                            )
                        else:
                            self.assertIn(target, state)
                            self.assertLess(int(target.split(":")[0]), turn)
                            old = state[target]
                            if op in ("UPDATE", "REPLACE"):
                                self.assertEqual(old["speaker"], speaker)
                                self.assertTrue(
                                    any(v != old[k] for k, v in fields.items())
                                )
                                state[target] = dict(
                                    **fields, speaker=old["speaker"], stances={}
                                )
                            else:
                                self.assertTrue(
                                    all(v == old[k] for k, v in fields.items())
                                )
                                if op == "WITHDRAW":
                                    self.assertEqual(old["speaker"], speaker)
                                    del state[target]
                                else:
                                    self.assertIn(op, ("CONTEST", "CONFIRM"))
                                    old["stances"][speaker] = op
                    self.assertEqual(state, expected)


if __name__ == "__main__":
    unittest.main()
