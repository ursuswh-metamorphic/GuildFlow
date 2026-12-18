"""Read-only release checks. No provider or credentials. Run in RI4."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

import score
from score import engine as e


class Integrity(unittest.TestCase):
    def setUp(self):
        self.item = {
            "action": "ship",
            "object": "cards",
            "condition": "by monday",
            "logic": "AND",
            "modality": "MUST",
            "polarity": "POS",
        }
        self.live = {"0:0": {**self.item, "speaker": "A", "stances": {"B": "CONTEST"}}}

    def test_decode(self):
        expected = {
            "op": "UPDATE",
            "target": "0:0",
            "items": [{**self.item, "condition": "by friday"}],
        }
        self.assertEqual(
            e.decode('[3,"0:0",{"condition":"by friday"}]', self.live, "B2"), expected
        )
        self.assertEqual(
            e.decode('["UPDATE","0:0",{"condition":"by friday"}]', self.live, "C2"),
            expected,
        )
        self.assertEqual(self.live["0:0"]["condition"], "by monday")
        self.assertEqual(e.decode('["CLARIFY"]', {}, "C0")["op"], "CLARIFY")
        self.assertEqual(e.decode('["ADD"]', {}, "B0"), {})

    def test_bad_fields(self):
        for patchtext in [
            "{}",
            '{"action":false}',
            '{"condition":"one","condition":"two"}',
            '{"speaker":"B"}',
            '{"op":"PAY"}',
            '{"__proto__":"GO"}',
        ]:
            self.assertFalse(e.decode('[3,"0:0",' + patchtext + "]", self.live, "B2"))
        self.assertFalse(e.decode('[3,"2:0",{"condition":"y"}]', self.live, "B2"))
        self.assertFalse(e.decode('["EXECUTE","0:0"]', self.live, "C2"))

    def test_scope(self):
        bad = e.decode('[3,"0:0",{"condition":"by friday"}]', self.live, "H2")
        msg = {"speaker": "B", "text": "by friday"}
        self.assertFalse(score.valid(self.live, msg, 1, bad))
        self.assertEqual(score.step(self.live, msg, 1, bad), self.live)

    def test_prefix_only(self):
        turns = [
            {"speaker": "A", "text": "propose"},
            {"speaker": "B", "text": "current"},
            {"speaker": "A", "text": "HIDDEN"},
        ]
        d = {"state": self.live, "turns": turns, "edges": {}}
        for mode in e.ARMS:
            q = e.make(d, 1, mode)
            self.assertNotIn("HIDDEN", json.dumps(q))
            self.assertEqual(q["LAST"], turns[1])
            self.assertEqual(len(q["examples"]), 4 if mode in ("B1", "R1") else 6)
        self.assertEqual(e.make(d, 1, "B1"), e.c.query(d, 1, "compact"))

    def test_gate(self):
        with (
            patch("score.read", return_value={"hashes": {"engine.py": "wrong"}}),
            self.assertRaises(ValueError),
        ):
            score.guard("test")
        with self.assertRaises(ValueError):
            score.guard("other")

    def test_saved(self):
        for part in ("dev", "val", "test"):
            path = Path(f"results/{part}.json")
            if not path.exists():
                continue
            score.guard(part)
            pts = score.read(path)
            self.assertEqual(pts, sorted(pts, key=score.rank))
            if part != "dev":
                self.assertEqual(
                    {v["arm"] for v in pts},
                    set(score.read(part + "-lock.json")["arms"]),
                )
            for v in pts:
                p = Path(f"runs/{part}-{v['arm']}.json")
                self.assertEqual(score.digest(p), v["sha"])
                groups = v["groups"]
                self.assertEqual(len(groups), 6)
                self.assertEqual(
                    score.ev.summarize(score.ev.aggregate(groups.values())),
                    v["metrics"],
                )
                if part != "test":
                    self.assertEqual(score.assess(p, score.rows(part)), v)
                self.assertEqual(v["counts"]["calls"], 34)
            if part == "test":
                winner = score.read("test-lock.json")["winner"]
                chosen = next(v for v in pts if v["arm"] == winner)
                expected = {
                    v["arm"]: score.ev.paired(chosen["groups"], v["groups"])
                    for v in pts
                    if v != chosen
                }
                self.assertEqual(expected, score.read("results/paired.json"))
            else:
                lock = score.read(("val" if part == "dev" else "test") + "-lock.json")
                self.assertEqual(lock["winner"], pts[0]["arm"])
                extra = (
                    [x["arm"] for x in pts if x["arm"] not in ("B0", "B1")][:2]
                    if part == "dev"
                    else [pts[0]["arm"]]
                )
                self.assertEqual(
                    lock["arms"], list(dict.fromkeys(["B0", "B1"] + extra))
                )


if __name__ == "__main__":
    unittest.main()
