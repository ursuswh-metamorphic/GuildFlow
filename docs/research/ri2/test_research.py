import gzip
import json
import unittest
from pathlib import Path

from bench import combine, digest, load, metrics, score
from extract import predict, reduce_events, valid


def turn(text, speaker="A"):
    return {"text": text, "speaker": speaker}


def trace(*turns):
    return predict(turns, "H", "B5")


class Research(unittest.TestCase):
    def setUp(self):
        self.add = turn("We must export invoices.")
        ((events, self.state),) = trace(self.add)
        self.event = events[0]

    def test_unknown_op_scope_and_span(self):
        for patch in (
            {"op": "SIGN"},
            {"op": "VOTE"},
            {"op": "RELEASE"},
            {"op": "EXEC"},
            {"start": True},
            {"end": 2},
            {"value": 3},
            {"recipient": "A"},
            {"modality": "OK"},
            {"polarity": "ANY"},
            {"action": "transfer"},
            {"target": "0:0"},
        ):
            e = {**self.event, **patch}
            self.assertFalse(valid(e, self.add, self.state))
            self.assertEqual(
                reduce_events(self.state, self.add, [e], 1, "B5"), self.state
            )

    def test_dissent(self):
        out = trace(
            self.add,
            turn("I oppose the proposal to export invoices.", "B"),
            turn("Withdraw export invoices.", "B"),
        )
        self.assertEqual(out[1][1]["0:0"]["stances"], {"B": "CONTEST"})
        self.assertEqual(out[1][1], out[2][1])
        self.assertEqual(out[2][0][0]["op"], "CLARIFY")

    def test_ambiguous(self):
        self.assertEqual(
            trace(self.add, self.add, turn("Withdraw my request."))[-1][0][0]["op"],
            "CLARIFY",
        )

    def test_missing_reference(self):
        self.assertEqual(trace(turn("Withdraw export invoices."))[0][1], {})
        self.assertEqual(
            trace(self.add, turn("Withdraw my request."), turn("Withdraw my request."))[
                -1
            ][1],
            {},
        )

    def test_literals(self):
        for literal in ["[DELETE]", "none", "[EOS]"]:
            out = trace(
                self.add,
                turn("Change the condition for my request to " + literal + "."),
            )
            self.assertEqual(out[-1][1]["0:0"]["condition"], literal.lower())
            self.assertEqual(out[0][1], self.state)

    def test_negation(self):
        events = trace(turn("We must not export and archive invoices unless signed."))[
            0
        ][0]
        self.assertEqual(
            [(e["action"], e["polarity"], e["condition"]) for e in events],
            [("export", "NEG", "unless signed"), ("archive", "NEG", "unless signed")],
        )

    def test_multiplicity(self):
        c = score(
            [([self.event, self.event], {})], {"events": [[self.event]], "states": [{}]}
        )
        self.assertEqual((c["addHit"], c["addPred"]), (1, 2))

    def test_frozen(self):
        for manifest, base in [
            ("pilot-hashes.json", "pilot"),
            ("dataset/freeze.json", "dataset"),
        ]:
            for p, h in json.loads(Path(manifest).read_bytes()).items():
                self.assertEqual(digest(Path(base) / p), h)
        for p, h in json.loads(Path("selection.json").read_bytes())["lock"].items():
            self.assertEqual(digest(Path(p)), h)

    def test_rescore(self):
        for split in ("development", "validation", "test"):
            gold = load(split, "labels")
            results = json.loads(Path(split + ".json").read_bytes())["arms"]
            raw = json.loads(gzip.decompress(Path(split + ".json.gz").read_bytes()))
            self.assertEqual(len(raw), 42)
            for arm, history in raw.items():
                self.assertEqual(history.keys(), gold.keys())
                counts = combine(score(history[k], g) for k, g in gold.items())
                self.assertEqual(metrics(counts), results[arm]["metrics"])
            if split != "development":
                history = json.loads(
                    gzip.decompress(Path("robust-" + split + ".json.gz").read_bytes())
                )
                counts = combine(score(history[k], g) for k, g in gold.items())
                self.assertEqual(
                    metrics(counts),
                    json.loads(Path("robust-" + split + ".json").read_bytes())[
                        "metrics"
                    ],
                )


if __name__ == "__main__":
    unittest.main()
