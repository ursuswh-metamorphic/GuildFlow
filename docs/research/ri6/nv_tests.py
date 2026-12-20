import json
import unittest
from pathlib import Path

from nv_overlap import overlap
from nv_probe import inputs, summary


class Replay(unittest.TestCase):
    def test_archive(self):
        r = json.loads(Path("nv_scores.json").read_bytes())
        items = json.loads(json.dumps(inputs()))
        self.assertEqual(len(items), 60)
        for old, new in zip(r["rows"], items, strict=True):
            self.assertEqual(new, {k: v for k, v in old.items() if k != "scores"})
            self.assertEqual(
                len(old["scores"]), len(old["pairs"]) if old["guard"] else 0
            )
            for triple in old["scores"]:
                self.assertAlmostEqual(sum(triple), 1, places=5)
        self.assertEqual(summary(r["rows"]), r["metrics"])

    def test_overlap(self):
        self.assertEqual(len(overlap()), 20)
        self.assertEqual(overlap(), json.loads(Path("nv_overlap.json").read_bytes()))
