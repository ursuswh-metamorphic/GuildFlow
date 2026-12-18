import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ri4_patch import BASE, apply, patch, run


class CopyTests(unittest.TestCase):
    def test_batch(self):
        orig = deepcopy(BASE)
        proposal = [patch(), patch(field="quantity", new="4")]
        out = apply(orig, "Le", proposal)
        self.assertEqual(out["a"]["deadline"], "Mon")
        self.assertEqual(out["a"]["quantity"], "4")
        self.assertEqual(out["a"]["rev"], 3)
        self.assertEqual(out["a"]["depends"], "b")
        self.assertEqual(out["b"], BASE["b"])
        self.assertIsNone(apply(out, "Le", proposal))
        self.assertEqual(orig, BASE)

    def test_atomic(self):
        for bad in [
            patch(),
            patch("b") | {"expected": True},
            patch("b") | {"old": "bad"},
            patch("b") | {"field": "owner"},
            patch("b") | {"id": "other"},
            None,
        ]:
            s = deepcopy(BASE)
            self.assertIsNone(apply(s, "Le", [patch(), bad]))
            self.assertEqual(s, BASE)
        self.assertIsNone(apply(BASE, "other", [patch()]))

    def test_aba(self):
        changed = apply(BASE, "Le", [patch()])
        restored = apply(
            changed, "Le", [patch() | {"old": "Mon", "new": "Fri", "expected": 3}]
        )
        self.assertIsNotNone(apply(restored, "Le", [patch()], "old"))
        self.assertIsNone(apply(restored, "Le", [patch()]))

    def test_grid(self):
        a = run()
        self.assertEqual(len(a["records"]), 224)
        self.assertEqual(a["summary"]["cas"]["failed"], ["value", "prior", "target"])
        self.assertTrue(all(r["exact"] for r in a["records"] if r["fault"] == "none"))
