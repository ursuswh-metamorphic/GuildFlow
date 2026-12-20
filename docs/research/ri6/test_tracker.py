import json
import unittest
from copy import deepcopy
from pathlib import Path

from archive import intersect
from bench import streams
from measure import run
from revision import Revised
from tracker import MODES, Tracker


class TestTracker(unittest.TestCase):
    def test_atomic_rollback(self):
        for mode in MODES:
            t = Tracker(mode)
            self.assertTrue(
                t.step("Ari", "Add A by 2028-01-01 and A by 2028-01-02.")[1]
            )
            self.assertEqual(t.state, {})
            self.assertFalse(t.anchors)

    def test_dependency_cycle_and_actor(self):
        t = Tracker("B4")
        t.step("Ari", "Add A by 2028-01-01 and B by 2028-01-02.")
        t.step("Ari", "A depends on B.")
        self.assertEqual(t.state["A"]["dep"], "B")
        old = deepcopy(t.state)
        self.assertTrue(t.step("Ari", "B depends on A.")[1])
        t.step("Bea", "Cancel A.")
        self.assertEqual(t.state, old)

    def test_read_only_archive(self):
        rows = intersect()
        self.assertEqual(len(rows), 28)
        self.assertFalse(
            any(r["combined"] == "pass" and not r["control"] for r in rows)
        )

    def test_prefix(self):
        ts = next(streams())[2]
        for mode in MODES:
            prefix = run(mode, ts[:32])["rows"]
            full = run(mode, ts)["rows"][:32]
            for r in prefix + full:
                r.pop("ns")
            self.assertEqual(prefix, full)
            if mode == "B0":
                self.assertTrue(all(r["exact"] for r in prefix))

    def test_replay(self):
        source = {(s, l): ts for s, l, ts in streams()}
        for line in Path("traces.jsonl").read_text(encoding="utf8").splitlines():
            mode, s, l, trace = json.loads(line)
            actual = run(mode, source[s, l])
            for row in actual["rows"]:
                row["ns"] = 0
            self.assertEqual(actual, trace)

    @unittest.expectedFailure
    def test_unhandled_future_condition(self):
        t = Revised()
        t.step("Ari", "Add A by 2028-01-01.")
        t.step("Ari", "Cancel A once the committee agrees.")
        # Negative research result. Do not silently qualify this branch.
        self.assertTrue(t.state["A"]["active"])
