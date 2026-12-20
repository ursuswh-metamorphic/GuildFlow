import json
import unittest
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import Mock

from gemini import Gemini, check_policy


class TestPolicy(unittest.TestCase):
    def setUp(self):
        self.p = {
            "date": datetime.now(UTC).date().isoformat(),
            "model": "gemini-helium",
            "tier": "FREE",
            "verified": True,
            "local_rpm": 1,
            "local_size_guard": 2304,
            "limit": 1,
            "local_dispatch_cap": 1,
        }
        self.models = {"models/" + self.p["model"]: [1, 2, ["generateContent"]]}

    def test_gates(self):
        check_policy(self.p, self.models)
        for k, v in [
            ("model", "gemini-4-carbon"),
            ("tier", "PAID"),
            ("date", "2000-01-01"),
            ("verified", False),
            ("local_rpm", 0),
            ("local_size_guard", 1024),
            ("local_dispatch_cap", 0),
            ("limit", 2),
        ]:
            with self.assertRaises(ValueError):
                check_policy({**self.p, k: v}, self.models)
        with self.assertRaises(ValueError):
            check_policy(self.p, {})

    def test_request(self):
        c = Mock()
        res = c.models.generate_content.return_value
        res.text = '{"ops":["ADD"]}'
        res.candidates = []
        res.usage_metadata.total_token_count = 15
        spec = json.loads(Path("pilot.json").read_bytes())[0]
        _, usage = Gemini(c).generate(dict(spec, model="gemini-helium"))
        self.assertEqual(usage["total"], 15)
        config = c.models.generate_content.call_args.kwargs["config"]
        self.assertTrue(config.automatic_function_calling.disable)
        self.assertIsNone(config.tools)
        self.assertEqual(config.response_json_schema, spec["schema"])
