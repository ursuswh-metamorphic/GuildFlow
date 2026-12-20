"""Post-freeze falsification checks, including a real independent head comparison."""

import unittest
from copy import deepcopy

import sv_eval as s


def checked(c, e, heads):
    if e[1]:
        h = heads.get(e[1])
        if type(h) is not int or c["histories"][e[1]][1][-1][0] != h:
            return "hold"
    return s.verdict(c, e, "none", "selective")


class Checks(unittest.TestCase):
    def setUp(self):
        self.c = next(c for _, name, _, c, *_ in s.cases() if name == "direct")
        self.e = ["CONFIRM", "A", ""]

    def test_heads(self):
        self.assertEqual(checked(self.c, self.e, {"A": 2}), "pass")
        for h in [1, 3, 2.0, None]:
            self.assertEqual(checked(self.c, self.e, {"A": h}), "hold")
        recovered = deepcopy(self.c)
        recovered["histories"]["A"][1].append([3, "Monday"])
        self.assertEqual(checked(recovered, self.e, {"A": 3}), "pass")
        self.assertEqual(recovered["histories"]["B"], self.c["histories"]["B"])

    def test_wrong_verifier(self):
        controls = [
            (c, e, bad["substitution"][:3])
            for group, name, _, c, e, g, _ in s.cases()
            if group == "old" and g
            for bad in s.load("causal_faults")
            if name == f"{bad['script']}-{bad['turn']}-gold"
        ]
        self.assertEqual(len(controls), 14)
        for c, e, bad in controls:
            self.assertEqual(s.verdict(c, e, "none", "joint", bad), "reject")
            self.assertEqual(s.verdict(c, bad, "none", "joint", e), "reject")

    def test_unresolved_regressions(self):
        for text, expected in [
            ("Sure, I approve the invoice. As if.", "pass"),
            ("I approve the invoice is what you want to hear, right.", "pass"),
            ("I approve the invoice!", "hold"),
        ]:
            self.c["current"][1] = text
            self.assertEqual(checked(self.c, self.e, {"A": 2}), expected)

    def test_archive(self):
        rows = s.json.loads((s.ROOT / "sv_results.json").read_bytes())["rows"]
        self.assertEqual(len(rows), 60)
        for row, (_, name, _, c, e, _, f) in zip(rows, s.cases(), strict=True):
            self.assertEqual(row["name"], name)
            for mode in s.MODES:
                self.assertEqual(s.verdict(c, e, f, mode), row[mode])
