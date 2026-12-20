import json
import unittest
from copy import deepcopy
from pathlib import Path

from neural_contract import validated
from neural_crosscheck import score as verify
from neural_patch import Memory
from neural_run import score
from neural_tables import read, table
from nh_compare import replay
from tracker import reduce_one


class NeuralTests(unittest.TestCase):
    def test_replay(self):
        self.assertEqual(score(read("neural_plans")), read("neural_scores"))
        self.assertEqual(
            table(), Path("MATCHED_BENCHMARK_RESULTS.md").read_text(encoding="utf8")
        )

    def test_verification(self):
        d = read("neural_crosscheck")
        self.assertEqual(verify(d["probs"]), d["scores"])
        self.assertEqual(json.loads(json.dumps(replay())), read("nh_results"))

    def test_boundary(self):
        m = Memory()
        reduce_one(m.state, "Ari", ["ADD", "Q", "2030-01-01"])
        old = deepcopy(m.state)

        def apply(actor, code, rev=1):
            return validated(
                m, actor, "Cancel Q.", code, members={"Ari", "Bea"}, heads={"Q": rev}
            )

        cancel = ["CANCEL", "id0", ""]
        for invalid in [
            None,
            "code",
            [["EXEC", "id0", ""]],
            [["CANCEL", [], ""]],
            [["NOOP", "", ""], cancel],
            [cancel, ["UNKNOWN", "", ""]],
        ]:
            self.assertFalse(apply("Ari", invalid))
        for actor in ["Other", "Bea"]:
            self.assertFalse(apply(actor, [cancel]))
        self.assertFalse(apply("Ari", [cancel], True))
        self.assertFalse(apply("Ari", [cancel], 2))
        self.assertEqual(m.state, old)
        self.assertEqual(apply("Ari", [cancel]), [["CANCEL", "Q", ""]])
        self.assertFalse(apply("Ari", [cancel]))

    def test_refined(self):
        for name, d in read("neural_refined")["variants"].items():
            payload = {"plans": [{name: r} for r in d["outputs"][:-24]]}
            self.assertEqual(score(payload)[name], d["scores"])

    def test_order_logits(self):
        from neural_order import summary

        d = read("order_scores")
        self.assertEqual(summary(d["calls"], read("order_labels")), d["metrics"])

    def test_propositions(self):
        from neural_proposition import totals

        d = read("neural_propositions")
        self.assertEqual(totals(d["outputs"]), d["metrics"])
