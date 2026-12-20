import json
import unittest
from pathlib import Path

from dialogue import LANGS, apply, inputs, request
from score_dialogue import canonical, compare, gold_after, replay


class Tracker(unittest.TestCase):
    def setUp(self):
        self.base, _ = apply(
            {},
            [1, "A", "label panel 1 after noon"],
            [["ADD", "label", "panel 1", "after noon", "POS"]],
        )

    def test_foreign(self):
        for e in [["REVOKE", "r1"], ["UPDATE", "r1", "after dusk", ""]]:
            self.assertEqual(
                apply(self.base, [2, "B", "drop panel 1 after dusk"], [e]),
                (self.base, False),
            )

    def test_partial_atomic(self):
        self.assertEqual(
            apply(
                self.base,
                [2, "B", "yes panel 1 but not panel 2"],
                [["CONFIRM", "r1"], ["REJECT", "r2"]],
            ),
            (self.base, False),
        )
        self.assertEqual(self.base["r1"]["stances"], {})

    def test_revision(self):
        prior, _ = apply(self.base, [2, "B", "reject panel 1"], [["REJECT", "r1"]])
        msg = [3, "A", "panel 1 after dusk"]
        e = [["UPDATE", "r1", "after dusk", ""]]
        result, accepted = apply(prior, msg, e)
        self.assertTrue(accepted)
        self.assertEqual(prior["r1"]["stances"], {"B": "REJECT"})
        self.assertEqual(result["r1"]["stances"], {})
        self.assertEqual(result["r1"]["revision"], 2)
        self.assertFalse(apply(result, msg, e)[1])

    def test_refuse_self_dependency(self):
        self.assertFalse(
            apply(
                self.base,
                [2, "A", "panel 1 after panel 1"],
                [["UPDATE", "r1", "after panel 1", "r1"]],
            )[1]
        )

    def test_prompt_scope(self):
        streams = inputs()
        spec = request(streams, {k: {} for k in LANGS}, 0)
        payload = json.loads(spec["prompt"].splitlines()[-1])
        for k, item in zip(LANGS, payload, strict=True):
            self.assertEqual(item, {"messages": streams[k][:8], "live": {}})
        self.assertEqual(spec["thinking"], "MINIMAL")
        self.assertEqual(spec["max"], 4096)

    def test_oracle(self):
        state = {k: {} for k in LANGS}
        n = 0
        for row in map(json.loads, Path("data/dev.jsonl").read_bytes().splitlines()):
            if row["turn"] > 32:
                continue
            k = row["lang"]
            expected = gold_after(state[k], row)
            _, state[k], metrics = compare(
                row, state[k], state[k], [canonical(e) for e in row["events"]]
            )
            self.assertEqual(state[k], expected)
            self.assertTrue(metrics["valid"])
            n += 1
        self.assertEqual(n, 96)

    def test_tamper(self):
        rows = json.loads(Path("dialogue.json").read_bytes())
        rows[0]["digest"] = "x"
        with self.assertRaisesRegex(ValueError, "drift"):
            replay(rows)

    def test_state_propagation(self):
        rows = json.loads(Path("dialogue.json").read_bytes())
        answer = json.loads(rows[0]["raw"])
        answer["rows"][0] = [["NOOP"]]
        rows[0]["raw"] = json.dumps(answer)
        with self.assertRaisesRegex(ValueError, "drift"):
            replay(rows)
