import json
import unittest
from pathlib import Path

from causal import build, initial, scripts, transition
from causal_endpoint import resume
from harness import key
from score_causal import evaluate, summarize


def saved():
    return json.loads(Path("causal.json").read_bytes())


class TestCausal(unittest.TestCase):
    def test_hidden_future(self):
        cases = scripts()
        live = list(map(initial, cases))
        for t in range(4):
            jobs, spec = build(cases, live, t)
            self.assertEqual(len(jobs), 6 if t < 3 else 18)
            for i, fault, payload in jobs:
                self.assertEqual(
                    set(payload), {"current", "past", "memory", "original"}
                )
                self.assertEqual(payload["past"], cases[i][5 : 5 + t])
                self.assertEqual(payload["current"], cases[i][5 + t])
                self.assertEqual(len(payload["past"]), t)
                if fault:
                    self.assertNotEqual(payload["memory"][fault], live[i][fault])
            self.assertEqual(
                json.loads(spec["prompt"].splitlines()[-1]), [j[2] for j in jobs]
            )

    def test_atomic_repair(self):
        c = scripts()[0]
        p = {"current": c[-1], "original": initial(c), "memory": initial(c)}
        p["memory"]["B"]["due"] = "Sunday"
        for row in [
            ["UPDATE", "A", "Monday", "B", "Saturday"],
            ["UPDATE", "A", "Wednesday", "B", "Tuesday"],
            ["UPDATE", "B", "Monday", "B", "Tuesday"],
        ]:
            self.assertEqual(transition(p, row), (p["memory"], False))
        result, ok = transition(p, ["UPDATE", "A", "Monday", "B", "Tuesday"])
        self.assertTrue(ok)
        self.assertEqual(result["B"], initial(c)["B"])
        self.assertEqual(p["memory"]["B"]["due"], "Sunday")
        p["memory"]["B"]["revision"] = 2
        self.assertFalse(transition(p, ["UPDATE", "A", "Monday", "B", "Tuesday"])[1])

    def test_wrong_actor(self):
        c = scripts()[0]
        p = {"current": ["Bob", "Monday"], "original": initial(c), "memory": initial(c)}
        self.assertFalse(transition(p, ["UPDATE", "A", "Monday", "", ""])[1])

    def test_replay(self):
        r = saved()
        history = [
            (a["digest"], a["status"], a["raw"], a["usage"], a["start_delta_s"])
            for a in r[:-1]
        ]
        self.assertEqual(key(resume(history)), r[-1]["digest"])
        scores = summarize(evaluate(r))
        self.assertEqual(
            [
                scores[k]["n"]
                for k in (
                    "natural",
                    "overwrite",
                    "unrelated",
                    "flip",
                    "denial",
                    "ambiguity",
                )
            ],
            [24, 6, 6, 4, 2, 6],
        )

    def test_tamper(self):
        rows = saved()
        answer = json.loads(rows[1]["raw"])
        answer["rows"][0] = ["NOOP", "", "", "", ""]
        rows[1]["raw"] = json.dumps(answer)
        with self.assertRaisesRegex(ValueError, "drift"):
            evaluate(rows)

    def test_spacing(self):
        rows = saved()
        rows[1]["start_delta_s"] = 2
        with self.assertRaisesRegex(ValueError, "spacing"):
            evaluate(rows)
