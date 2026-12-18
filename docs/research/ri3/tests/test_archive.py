"""Audit the released archive offline, including selection and paired inference."""

import json
import sys
import unittest
from pathlib import Path

sys.path[:0] = ["implementations", "experiments"]
from check_lock import check
from evaluate import paired, score, sha


def read(file):
    return json.loads(Path(file).read_bytes())


class Archive(unittest.TestCase):
    def test_selection(self):
        lock = read("configs/lock.json")
        reg = read("results/registry.json")
        self.assertEqual(lock["sources"], reg["sources"])
        for p, digest in {**lock["sources"], **reg["components"]}.items():
            self.assertEqual(sha(p), digest, p)
        arms = [v for v in reg["runs"].values() if v["gpu"] and v["part"] == "val"]
        arms.sort(
            key=lambda v: (
                -v["merit"],
                -(v["metrics"]["condition"] or 0),
                v["tokensOut"],
            )
        )
        self.assertEqual(
            lock["validation"], [[v["mode"], v["merit"], v["sha256"]] for v in arms]
        )
        self.assertEqual(lock["chosen"], arms[0]["mode"])
        self.assertEqual(lock["comparison"], "direct")
        with self.assertRaises(ValueError):
            check(["gate"])
        with self.assertRaises(ValueError):
            check(["direct", "direct"])
        with self.assertRaises(FileExistsError):
            check(["direct"])

    def test_replay(self):
        reg = read("results/registry.json")
        paths = {p.as_posix() for p in Path("predictions").glob("*.json")}
        self.assertEqual(paths, {r["prediction"] for r in reg["runs"].values()})
        for key, r in reg["runs"].items():
            with self.subTest(run=key):
                self.assertEqual(sha(r["prediction"]), r["sha256"])
                self.assertEqual(sha(r["result"]), r["resultSha"])
                raw = read(r["prediction"])
                self.assertEqual(key, raw["part"] + "-" + raw["mode"])
                saved = read(r["result"])
                for method in ("selective", "reset", "span"):
                    replay = json.loads(json.dumps(score(raw, method)))
                    self.assertEqual(replay, saved[method])
                self.assertEqual(r["metrics"], saved["selective"]["metrics"])

    def test_paired(self):
        reg = read("results/registry.json")
        pair = read("results/paired.json")
        lock = read("configs/lock.json")
        self.assertEqual(pair["order"], [lock["chosen"], lock["comparison"]])
        self.assertEqual(
            {
                v["mode"]
                for v in reg["runs"].values()
                if v["part"] == "test" and v["gpu"]
            },
            set(pair["order"]),
        )
        groups = [
            read(f"results/test-{mode}.json")["selective"]["groups"]
            for mode in pair["order"]
        ]
        self.assertEqual(len(groups[0]), 7)
        self.assertEqual(groups[0].keys(), groups[1].keys())
        self.assertEqual(pair["bootstrap"], json.loads(json.dumps(paired(*groups))))
