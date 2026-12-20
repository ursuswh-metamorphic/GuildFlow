import json
import unittest
from pathlib import Path

from mem_probe import check, digest, graph, join, run


class Memory(unittest.TestCase):
    def test_replay(self):
        rows = run()
        self.assertEqual(rows, json.loads(Path("mem_results.json").read_text()))
        for r in rows:
            self.assertEqual(r["turn"], r["cumulative"]["full"])
            for fault, tests in r["faults"].items():
                self.assertEqual(
                    tests["content"], "match" if fault == "clean" else "hold"
                )
                self.assertEqual(tests["archive"], "restored")
                self.assertEqual(tests["bad_archive"], "hold")

    def test_positions(self):
        rows = [
            (1, "Ari", "ADD", "A", "Monday"),
            (2, "Chi", "CONFIRM", "A", ""),
            (3, "Bea", "REJECT", "A", ""),
            (4, "Chi", "WITHDRAW", "A", ""),
            (5, "Ari", "UPDATE", "A", "Friday"),
        ]
        for replay in (join, graph):
            self.assertEqual(
                replay(rows[:3])["A"][0][1], {"Chi": "CONFIRM", "Bea": "REJECT"}
            )
            self.assertEqual(replay(rows[:4])["A"][0][1], {"Bea": "REJECT"})
            self.assertEqual(
                replay(rows)["A"][0], ([(1, "Monday", True), (5, "Friday", True)], {})
            )

    def test_untrusted_head(self):
        rows = [(1, "Ari", "ADD", "A", "Monday")]
        # Even a valid digest cannot establish that its source is current.
        self.assertTrue(check(rows, (1, digest(rows)), "content"))
        self.assertFalse(check(rows, (2, digest(rows)), "content"))
