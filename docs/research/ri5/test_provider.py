import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from harness import execute


class Stub:
    def __init__(self, items):
        self.items = iter(items)

    def generate(self, spec):
        value = next(self.items)
        if isinstance(value, int):
            error = Exception("private")
            error.code = value
            raise error
        return value, {"tokens": 5}


class Test(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name) / "runs.sqlite"
        self.spec = {"schema": {"type": "integer"}}

    def call(self, seq, limit=3):
        return execute(Stub(seq), self.db, self.spec, limit, sleep=lambda _: None)

    def test_retry_cache(self):
        self.assertEqual(self.call([503, 502, "1"]), self.call([]))
        self.spec["prompt"] = "other"
        with self.assertRaisesRegex(RuntimeError, "budget"):
            self.call(["1"])

    def test_quota(self):
        with self.assertRaisesRegex(RuntimeError, "http429"):
            self.call([429, "1"])
        with self.assertRaisesRegex(RuntimeError, "previous"):
            self.call(["1"])

    def test_auth(self):
        with self.assertRaisesRegex(RuntimeError, "http401"):
            self.call([401, "1"])

    def test_invalid(self):
        with self.assertRaisesRegex(RuntimeError, "invalid"):
            self.call(["true"])

    def test_pending(self):
        self.call(["1"])
        with closing(sqlite3.connect(self.db, isolation_level=None)) as con:
            con.execute("UPDATE calls SET status='pending'")
        with self.assertRaisesRegex(RuntimeError, "previous"):
            self.call(["1"])

    def test_cap(self):
        with self.assertRaisesRegex(RuntimeError, "budget"):
            self.call([503, "1"], 1)

    def test_other_prompt_after_quota(self):
        with self.assertRaisesRegex(RuntimeError, "http429"):
            self.call([429])
        self.spec["prompt"] = "different"
        with self.assertRaisesRegex(RuntimeError, "reconciliation"):
            self.call(["1"])

    def test_transient_resolved(self):
        self.call([503, "1"])
        self.spec["prompt"] = "different"
        self.assertEqual(self.call(["2"])[0], 2)
