import json
import unittest
from unittest.mock import Mock

from followup import specs
from gemini import Gemini
from score_followup import read, score


def questions(case):
    return json.loads(case["prompt"].split("\n")[1])


class TestFollowup(unittest.TestCase):
    def test_controls(self):
        original = read("batches")[2]
        full, small, first, last = specs()
        self.assertEqual(
            full, dict(original, max=4096, model="gemini-helium", sdk="3.12.0")
        )
        self.assertEqual(small, dict(full, thinking="MINIMAL"))
        self.assertEqual(questions(first) + questions(last), questions(original))
        for half in [first, last]:
            self.assertEqual(len(questions(half)), 5)
            self.assertNotIn("thinking", half)
            self.assertEqual(half["schema"]["properties"]["answers"]["maxItems"], 5)

    def test_sdk(self):
        for i, spec in enumerate(specs()):
            c = Mock()
            c.models.generate_content.return_value.candidates = []
            Gemini(c).generate(spec)
            config = c.models.generate_content.call_args.kwargs["config"]
            self.assertEqual(config.max_output_tokens, 4096)
            if i == 1:
                self.assertEqual(config.thinking_config.thinking_level.value, "MINIMAL")
            else:
                self.assertIsNone(config.thinking_config)

    def test_reordered(self):
        row = read("helium4096")
        with self.assertRaisesRegex(ValueError, "request"):
            score(row[::-1])

    def test_spacing(self):
        row = read("helium4096")
        row[1]["start_delta_s"] = 0
        with self.assertRaisesRegex(ValueError, "spacing"):
            score(row)

    def test_split_missing(self):
        row = read("helium4096")
        self.assertEqual(score(row[:3])["split"]["attempted"], 5)

    def test_invalid(self):
        row = read("helium4096")
        row[0]["status"] = "invalid_or_unavailable"
        self.assertEqual(score(row)["default"]["exact"], 0)
