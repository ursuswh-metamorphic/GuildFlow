import json
import unittest
from pathlib import Path

from e1 import experiment as first
from e2 import experiment as second
from e2_stress import audit
from grounded import Grounded


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


class Extraction(unittest.TestCase):
    def test_stop(self):
        (stop,) = read("recheck")
        (previous,) = read("completion")
        self.assertEqual(stop["digest"], previous["digest"])
        self.assertGreater(stop["start_delta_s"] - previous["start_delta_s"], 65)
        self.assertEqual(
            (stop["status"], stop["raw"], stop["usage"]), ("http429", None, {})
        )

    def test_replay(self):
        self.assertEqual(first(), read("e1"))
        self.assertEqual(second(), read("e2"))
        self.assertEqual(audit(), read("e2_stress"))

    def test_id_not_pronoun(self):
        t = Grounded()
        t.step("Ari", "Add I by 2028-01-01.")
        t.step("Dan", "I support I.")
        self.assertEqual(t.state["I"]["votes"], {"Dan": "CONFIRM"})

    def test_sibling_and_actor(self):
        t = Grounded()
        t.step("Ari", "Add C by 2028-01-01 and D by 2028-02-02.")
        for actor, text in [
            ("Ari", "C and D by 2028-03-03 and 2028-04-04."),
            ("Chi", "Move C to 2028-04-04."),
            ("Ari", "Move D to 2028-02-30."),
            ("Dan", "Bea said I support D."),
            ("Ari", "Cancel C once the committee agrees."),
        ]:
            t.step(actor, text)
        self.assertEqual([v["rev"] for v in t.state.values()], [1, 1])
        self.assertFalse(t.state["D"]["votes"])

    def test_no_future(self):
        t = Grounded()
        with self.assertRaises(ValueError):
            t.step("Dan", "Yes", oracle=[["CONFIRM", "X", ""]])
