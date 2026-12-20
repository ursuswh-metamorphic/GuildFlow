import json
import unittest
from copy import deepcopy

from score_verification import evaluate, read
from verify_guard import bind, candidate, eligible
from verify_live import contexts, request


class Verification(unittest.TestCase):
    def setUp(self):
        self.c = next(c for i, c in contexts(0) if i == ("new", 0, 0))
        self.answer = ["UPDATE", "A", "Friday", self.c["current"][1]]
        self.p = candidate(self.c, self.answer[:3])

    def test_isolation(self):
        seen = set()
        for step in range(4):
            batch = contexts(step)
            self.assertEqual(len({i[:2] for i, c in batch}), 10)
            body = json.loads(request(step)["prompt"].splitlines()[-1])
            self.assertEqual(body, [c for i, c in batch])
            for i, c in batch:
                self.assertEqual(set(c), {"current", "past", "histories"})
                self.assertNotIn(i, seen)
                seen.add(i)
        self.assertEqual(len(seen), 40)

    def test_siblings(self):
        sibling = next(c for i, c in contexts(1) if i == ("new", 0, 1))
        self.assertEqual(self.c["current"], sibling["current"])
        self.assertFalse(eligible(sibling, self.p, bind(sibling, self.answer)))
        self.assertFalse(
            eligible(
                sibling, candidate(sibling, self.answer[:3]), bind(self.c, self.answer)
            )
        )

    def test_actor(self):
        self.p["actor"] = "Bea"
        self.assertFalse(eligible(self.c, self.p, bind(self.c, self.answer)))

    def test_authority(self):
        self.c["current"][0] = "Bea"
        self.assertFalse(
            eligible(
                self.c, candidate(self.c, self.answer[:3]), bind(self.c, self.answer)
            )
        )

    def test_history_faults(self):
        for hist in [
            [],
            [[1, "a"], [3, "b"]],
            [[1, "a"], [1, "b"]],
            [[2, "x"], [1, "b"]],
            [[True, "x"]],
            [[1]],
            [[1, ""]],
        ]:
            c = deepcopy(self.c)
            c["histories"]["A"][1] = hist
            self.assertFalse(
                eligible(c, candidate(c, self.answer[:3]), bind(c, self.answer))
            )

    def test_base(self):
        for x in [[2, "Wednesday"], [3, "Wednesday"], None, [3.0, "Thursday"]]:
            p = dict(self.p, base=x)
            self.assertFalse(eligible(self.c, p, bind(self.c, self.answer)))

    def test_provenance(self):
        for quote in ["", "Friday again", "Move that one"]:
            self.assertFalse(
                eligible(self.c, self.p, bind(self.c, [*self.answer[:3], quote]))
            )

    def test_drift(self):
        reply = bind(self.c, self.answer)
        self.c["histories"]["A"][1].append([4, "Sunday"])
        self.assertFalse(eligible(self.c, self.p, reply))

    def test_archive(self):
        rows = evaluate(read("verification"))
        self.assertEqual(len(rows), 64)
        self.assertEqual(sum(r["good"] for r in rows), 30)

        self.assertEqual(rows, evaluate(read("verification")[:-1]))
        self.assertTrue(all(r["guard"] == r["good"] for r in rows))
        self.assertEqual(sum(r["model"] and not r["good"] for r in rows), 12)

    def test_stop_on_quota(self):
        journal = read("verification")
        for bad in [
            journal + [journal[-1]],
            journal[:-1] + [dict(journal[-1], raw="{}")],
        ]:
            with self.assertRaises(ValueError):
                evaluate(bad)

    def test_common_failure(self):
        from verification_stress import stress

        rows = stress()
        self.assertEqual(len(rows), 14)
        self.assertTrue(
            all(
                r["control_pass"]
                and not r["archived_bad_pass"]
                and r["correlated_bad_pass"]
                for r in rows
            )
        )

    def test_corrupt_digest(self):
        journal = read("verification")
        journal[0]["digest"] = "invalid"
        with self.assertRaisesRegex(ValueError, "mismatch"):
            evaluate(journal)
