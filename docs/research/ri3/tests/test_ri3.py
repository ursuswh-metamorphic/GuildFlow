import base64
import hashlib
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

sys.path[:0] = ["implementations", "experiments"]
import model
from evaluate import paired, score


class Checks(unittest.TestCase):
    def test_transfers(self):
        frozen = json.loads(Path("datasets/freeze.json").read_bytes())["sha256"]
        for name, h in frozen.items():
            self.assertEqual(
                hashlib.sha256(Path("datasets", name).read_bytes()).hexdigest(), h
            )
        for part in ("dev", "val", "test"):
            script = subprocess.check_output(
                [sys.executable, "experiments/pack.py", part]
            )
            blobs = re.findall(rb"b64decode\(b'([^']+)'", script)
            self.assertEqual(len(blobs), 1)
            for row in map(json.loads, base64.b64decode(blobs[0]).splitlines()):
                self.assertEqual(set(row), {"id", "turns"})
                self.assertTrue(row["id"].isdigit())
                for t in row["turns"]:
                    self.assertEqual(set(t), {"speaker", "text"})

    def test_prefix(self):
        d = {
            "id": "SECRET",
            "turns": [
                {"speaker": "Pat", "text": "hello"},
                {"speaker": "P", "text": "FUTURE"},
            ],
            "state": {},
        }
        for mode in [
            "current",
            "direct",
            "memory",
            "few",
            "retrieve",
            "hybrid",
            "full",
        ]:
            obj = model.prepare(d, 0, mode, [])
            self.assertNotIn("SECRET", str(obj))
            self.assertNotIn("FUTURE", str(obj))

    def test_compact(self):
        import compact

        self.assertEqual(
            compact.parse('[5,"0:1"]'), {"op": "WITHDRAW", "target": "0:1", "items": []}
        )
        for bad in ("[true]", "[8]", "[4]", "[5,1]", '[2,["a"]]', "[0] [1]"):
            self.assertEqual(compact.parse(bad), {})
        self.assertEqual(
            compact.parse('[2,["Tạo","BẢN SAO","","MUST","NEG","SINGLE"]]')["items"][0][
                "object"
            ],
            "bản sao",
        )

    def test_inheritance(self):
        from provenance import link

        turn = {"speaker": "A", "text": "Xuất đơn, xuất đơn."}
        ev = link(turn, 0, "action", "xuất")
        self.assertFalse(ev["unique"])
        self.assertEqual(ev["intervals"], [[0, 4], [10, 14]])

    def test_stable_prefix(self):
        import compact

        d = {
            "turns": [
                {"text": "x", "speaker": "A"},
                {"text": "z", "speaker": "B"},
                {"text": "future", "speaker": "C"},
            ],
            "state": {},
        }
        for mode in ("compact", "zero", "window", "units", "retrieved", "relevant"):
            self.assertNotIn("future", str(compact.query(d, 1, mode)))

    def test_gate_replay(self):
        import registry

        docs = [
            json.loads(line)
            for line in Path("datasets/inputs/dev.jsonl").read_bytes().splitlines()
        ]
        rows = {
            str(i): [
                {
                    "calls": [{"raw": "[0"}],
                    "event": {"op": "NOOP", "target": "", "items": []},
                    "valid": True,
                }
                for t in d["turns"]
            ]
            for i, d in enumerate(docs)
        }
        self.assertEqual(
            registry.check(
                {"rows": rows, "part": "dev", "mode": "gate", "config": model.CONFIG}
            )["decoded"],
            33,
        )

    def test_flat(self):
        import compact

        a = '[2,"send","mail","","MUST","POS","SINGLE"]'
        self.assertEqual(compact.parse(a), {})
        self.assertEqual(
            compact.parse(a, True),
            compact.parse('[2,["send","mail","","MUST","POS","SINGLE"]]'),
        )
        self.assertEqual(compact.parse('[2,"send","mail","","MUST","POS"]', True), {})

    def test_reject(self):
        for sample in (
            '{"op":"SIGN","op":"NOOP"}',
            '{"x":{"a":1,"a":2}}',
            "[]",
            "not JSON",
            "__import__('os')",
        ):
            self.assertEqual(model.read(sample), {})

    def test_oracle_and_null(self):
        for part in ("dev", "val"):
            result = score(
                json.loads(Path(f"predictions/{part}-oracle.json").read_bytes())
            )
            self.assertEqual(result["metrics"]["jga"], 1)
            self.assertEqual(result["metrics"]["delta"], 1)
            self.assertEqual(paired(result["groups"], result["groups"])["jga"], [0, 0])
            self.assertEqual(
                score(json.loads(Path(f"predictions/{part}-empty.json").read_bytes()))[
                    "metrics"
                ]["f1"],
                0,
            )


if __name__ == "__main__":
    unittest.main()
