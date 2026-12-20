import json
import unittest
from pathlib import Path

from qwen.paired import operation, unwrap


class Pairs(unittest.TestCase):
    def test_wrapper(self):
        for s in ('[["ADD"],["UPDATE"]]', '[["ADD"],1]', "[[", "[]", "[2]"):
            self.assertEqual(unwrap(s, dict), (s, False))
        self.assertEqual(unwrap('[[["ADD"]]]', dict), ('[["ADD"]]', True))

    def test_type(self):
        for s in ("[true]", "[1.0]", "[-1]", '["0"]', "[1]"):
            self.assertIsNone(operation(s, False, ["NOOP"]))

    def test_recount(self):
        gold = [
            json.loads(s)
            for s in Path("../ri4/data/dev.jsonl").read_bytes().splitlines()
        ]
        pairs = json.loads(Path("qwen/paired.json").read_bytes())
        codes = [
            "NOOP",
            "CLARIFY",
            "ADD",
            "UPDATE",
            "REPLACE",
            "WITHDRAW",
            "CONFIRM",
            "CONTEST",
        ]
        for arm, correct, edits in [
            ("B0", 18, 0),
            ("B2", 20, 1),
            ("C0", 30, 7),
            ("C2", 29, 5),
        ]:
            subset = pairs["B" + arm[1] + "C" + arm[1]]["pairs"]
            rows = json.loads(Path("../ri4/runs/dev-" + arm + ".json").read_bytes())[
                "rows"
            ]
            hits = []
            counts = 0
            for j, d in enumerate(gold):
                for i, t in enumerate(d["turns"]):
                    edit = t["op"] in ("UPDATE", "REPLACE")
                    counts += edit
                    raw = rows[str(j)][i]["calls"][0]["raw"]
                    try:
                        x = json.loads(raw)
                    except ValueError:
                        x = []
                    if len(x) == 1 and isinstance(x[0], list):
                        x = x[0]
                    expected = codes.index(t["op"]) if arm.startswith("B") else t["op"]
                    ok = bool(x) and type(x[0]) == type(expected) and x[0] == expected
                    if ok:
                        hits.append(edit)
                    for r in subset:
                        if (j, i) == (r["project"], r["turn"]):
                            self.assertEqual(ok, r[arm]["correct"])
            self.assertEqual((len(hits), sum(hits)), (correct, edits))
            self.assertEqual(counts, 10)
