"""Post-challenge replay. Only change the candidate boundary, never edit saved runs."""

import re
import sys
import unittest
from pathlib import Path

from score import dump, engine, ev, read, rows, step, valid


def guarded(event, t, state):
    if not engine.review(event, t, state):
        return False
    if event.get("op") not in ("UPDATE", "REPLACE"):
        return True
    old = state.get(event["target"])
    if not old or len(event["items"]) != 1:
        return False
    new = event["items"][0]
    if all(old[k] == v for k, v in new.items()):
        return False
    if old["polarity"] != new["polarity"]:
        return False
    if old["condition"] and not new["condition"]:
        return bool(
            re.search(
                r"\b(remove|drop|clear|bỏ)\s+(?:the\s+)?(?:condition|exception|ngoại lệ|điều kiện)\b",
                t["text"].lower(),
            )
        )
    return True


class Challenge(unittest.TestCase):
    def test_stance(self):
        self.item = {
            "action": "send",
            "object": "alert",
            "condition": "after approval",
            "modality": "MUST",
            "polarity": "POS",
            "logic": "SINGLE",
        }
        live = {"0:0": {**self.item, "speaker": "A", "stances": {"B": "CONTEST"}}}
        for changes, text, ok in [
            ({}, "No change.", False),
            ({"polarity": "NEG"}, "No change.", False),
            ({"condition": ""}, "We dropped nothing.", False),
            ({"condition": ""}, "Drop the condition.", True),
            ({"condition": "after lunch"}, "Delay until after lunch.", True),
            ({"polarity": "NEG"}, "Do not send an alert after approval.", False),
        ]:
            e = {"op": "UPDATE", "target": "0:0", "items": [{**self.item, **changes}]}
            t = {"speaker": "A", "text": text}
            assert valid(live, t, 2, e)
            self.assertEqual(guarded(e, t, live), ok)
            self.assertEqual(
                step(live, t, 2, e if ok else {})["0:0"]["stances"],
                {} if ok else {"B": "CONTEST"},
            )


def replay(part):
    docs = rows(part)
    out = {}
    for p in sorted(Path("runs").glob(part + "-*.json")):
        data = read(p)
        for mode in ["original", "guard", "no_review", "no_source", "reset"]:
            sums = []
            for i, d in enumerate(docs):
                s = {}
                trace = []
                for j, (r, t) in enumerate(
                    zip(data["rows"][str(i)], d["turns"], strict=True)
                ):
                    t = {k: t[k] for k in ("speaker", "text")}
                    e = r["event"]
                    if mode == "guard" and not guarded(e, t, s):
                        e = {}
                    if mode == "no_review" and r["rejected"]:
                        e = engine.decode(r["calls"][0]["raw"], s, data["mode"])
                    trace.append({"event": e})
                    s = step(s, t, j, e)
                sums.append(
                    ev.count(
                        trace,
                        d,
                        {"no_source": "span", "reset": "reset"}.get(mode, "selective"),
                    )[0]
                )
            out.setdefault(data["mode"], {})[mode] = ev.summarize(ev.aggregate(sums))
    dump(f"results/replay-{part}.json", out)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main()
    elif sys.argv[1] in ("dev", "val", "test"):
        replay(sys.argv[1])
