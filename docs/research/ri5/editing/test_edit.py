import unittest

from probe import apply, evaluate, fixture


class TransitionChecks(unittest.TestCase):
    def test_replay_stale_revision(self):
        _, prior, body, meta, _, history = fixture("A", 0, 0, 0, "valid")
        accepted, state, log = apply("patch", "A", prior, body, meta, history)
        self.assertTrue(accepted)
        self.assertEqual(
            apply("patch", "A", state, body, meta, log), (False, state, history)
        )

    def test_carry_dissent(self):
        for row in evaluate()["cases"]:
            for key in ["patch", "row", "snapshot"]:
                accepted, state, history = row["results"][key]
                self.assertEqual(accepted, row["spec"][-1] == "valid")
                self.assertEqual(history, row["dissent"])
                if not accepted:
                    self.assertEqual(state, row["prior"])

    def test_unchecked_owner_rewrite_counterexample(self):
        _, prior, body, meta, _, history = fixture("B", 0, 0, 0, "valid")
        body["B"]["owner"] = "Bo"
        for key in ["row", "snapshot", "patch"]:
            _, state, _ = apply(key, "B", prior, body, meta, history)
            self.assertEqual(state["B"]["owner"], "Lin" if key == "patch" else "Bo")
