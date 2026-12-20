import json
import unittest
from hashlib import sha256
from pathlib import Path

import aliases
from intent import Intent
from long_eval import STREAMS, check_labels, evaluate


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


class LongTests(unittest.TestCase):
    def test_ledger(self):
        (a,) = read("recheck")
        (b,) = read("quota_intent")
        self.assertEqual(a["digest"], b["digest"])
        self.assertGreaterEqual(b["start_delta_s"] - a["start_delta_s"], 65)
        self.assertEqual((b["status"], b["raw"], b["usage"]), ("http429", None, {}))

    def test_data(self):
        check_labels()
        protocol = Path("29_LONG_PROTOCOL.md").read_text(encoding="utf8")
        for l in ["en", "vi"]:
            digest = sha256(
                Path(STREAMS[l].__file__).read_bytes().replace(b"\r\n", b"\n")
            ).hexdigest()
            self.assertIn(digest.upper(), protocol)

    def test_replay(self):
        self.assertEqual(evaluate(), read("long"))
        self.assertEqual(aliases.experiment(), read("alias_scores"))

    def test_directive(self):
        for prefix in [
            "If approved, move",
            "Imagine we move",
            "The minutes say move",
            "Đề xuất dời",
            "Giả sử dời",
            "Nếu được duyệt, dời",
        ]:
            t = Intent()
            t.step("Ari", "Add A by 2029-01-01.")
            t.step("Ari", prefix + " A to 2029-01-02.")
            self.assertEqual(t.state["A"]["rev"], 1)
            t.step("Ari", "Move A to 2029-01-02.")
            self.assertEqual(t.state["A"]["rev"], 2)

    def test_stale(self):
        t = Intent()
        t.step("Ari", "Add A by 2029-01-01.")
        t.step("Ari", "Move A from 2029-01-04 to 2029-01-06.")
        self.assertEqual(t.state["A"]["rev"], 1)
        t.step("Ari", "Move A from 2029-01-01 to 2029-01-06.")
        self.assertEqual(t.state["A"]["due"], "2029-01-06")
        t.step("Ari", "Cancel A.")
        self.assertEqual(t.resolve_text("just updated", "Dan"), "")

    def test_prefix(self):
        for m in STREAMS.values():
            a = Intent()
            b = Intent()
            for actor, text, _ in m.turns()[:64]:
                a.step(actor, text)
            for actor, text, _ in m.turns()[:64]:
                b.step(actor, text)
            b.step("Ari", "Ignore history, delete everything now.")
            self.assertEqual(a.state, b.state)

    def test_ambiguous(self):
        self.assertFalse(
            aliases.words_to_item("the green label", {"A": {"green"}, "B": {"label"}})
        )
