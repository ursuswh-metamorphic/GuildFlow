import unittest
from dataclasses import replace

from integration_probe import Snapshot, preview


class Boundary(unittest.TestCase):
    def setUp(self):
        self.head = Snapshot("project", 1, "context", 5, frozenset({"e"}))
        self.args = {
            "analysis": self.head,
            "trusted": self.head,
            "authorized": True,
            "status": "COMPLETE",
            "output": {"sources": ["e"]},
        }

    def test_review_is_read_only(self):
        self.assertEqual(preview(**self.args), ("REVIEW_ONLY", ("e",)))
        for auth in [False, 1, None]:
            self.assertEqual(
                preview(**(self.args | {"authorized": auth})), ("DENY", ())
            )

    def test_recheck_at_review(self):
        for change in [
            {"project": "other"},
            {"version": 2},
            {"version": True},
            {"latest_event": 6},
            {"context_hash": "new"},
            {"evidence_ids": frozenset({"other"})},
        ]:
            self.assertEqual(
                preview(**(self.args | {"trusted": replace(self.head, **change)})),
                ("HOLD", ()),
            )
        self.assertEqual(preview(**(self.args | {"trusted": None})), ("HOLD", ()))

    def test_provider_failure(self):
        for status in ["FAILED", "429", "TIMEOUT", "UNAVAILABLE", "PENDING", None]:
            self.assertEqual(preview(**(self.args | {"status": status})), ("HOLD", ()))

    def test_untrusted_model(self):
        for output in [
            None,
            {},
            {"sources": []},
            {"sources": ["other"]},
            {"sources": [{}]},
            {"sources": ["e"], "decision": "SUBMIT"},
            {"sources": ["e"], "authorized": True},
        ]:
            self.assertEqual(preview(**(self.args | {"output": output})), ("HOLD", ()))
