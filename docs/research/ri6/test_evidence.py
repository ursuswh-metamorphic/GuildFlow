"""Public replay without credentials or writes."""

import hashlib
import json
import unittest
from pathlib import Path

import challenge
import mem_probe
from bench import streams
from dst_anchor import trials
from narrow_cancel import probe
from revision import Revised
from tables import load, table


class Evidence(unittest.TestCase):
    def test_data(self):
        digest = hashlib.sha256(
            json.dumps(
                list(streams()), ensure_ascii=False, separators=(",", ":")
            ).encode()
        ).hexdigest()
        self.assertIn(
            digest, Path("10_EVALUATION_PROTOCOL.md").read_text(encoding="utf8")
        )

    def test_challenge(self):
        digest = hashlib.sha256(
            Path("challenge.py").read_bytes().replace(b"\r\n", b"\n")
        ).hexdigest()
        self.assertIn(
            digest, Path("20_SELECTED_ARCHITECTURE.md").read_text(encoding="utf8")
        )
        self.assertEqual(
            challenge.probe() + challenge.probe(("R",), Revised),
            load("comparison")["blind"],
        )
        self.assertEqual(probe(), load("followup")[0])

    def test_memory(self):
        self.assertEqual(json.loads(json.dumps(mem_probe.run())), load("mem_results"))
        self.assertEqual(trials(), load("dst_results"))

    def test_docs(self):
        self.assertEqual(
            table(), Path("13_EXPERIMENT_RESULTS.md").read_text(encoding="utf8")
        )
