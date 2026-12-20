import functools
import json
import operator
import unittest
from pathlib import Path

from nm_probe import summarize


class Replay(unittest.TestCase):
    def test_replay(self):
        data = json.loads(Path("nm_results.json").read_bytes())
        for lang, rows in data["rows"].items():
            self.assertEqual(summarize(rows), data["metrics"][lang])
            for row in rows:
                self.assertEqual(row["ranked"]["graph"], row["ranked"]["join"])
                for order in row["ranked"].values():
                    self.assertTrue(all(v[2] < row["turn"] for v in order))
        self.assertEqual(
            summarize(functools.reduce(operator.iadd, data["rows"].values(), [])),
            data["metrics"]["all"],
        )
