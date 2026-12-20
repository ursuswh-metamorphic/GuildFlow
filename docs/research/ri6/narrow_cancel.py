"""Post-hoc bounded grammar ablation for cancellations. Holds rather than edits."""

import json
import re
from pathlib import Path
from unittest.mock import patch

from bench import streams
from extract import CANCEL, predict
from measure import run, summary
from revision import Revised


class Narrow(Revised):
    def step(self, actor, text, oracle=None, first_only=False):
        events = predict(actor, text) if oracle is None else oracle
        if any(e[0] == "CANCEL" for e in events) and not re.fullmatch(
            rf"(?i:{CANCEL}) [A-Z](?i: now| immediately| ngay)?[.!]?", text.strip()
        ):
            return [], True
        return super().step(actor, text, events, first_only)


def probe():
    cases = []
    for mode in (Revised, Narrow):
        for good, words in [
            (
                True,
                [
                    "Cancel A.",
                    "Hủy A ngay.",
                    "Cancel A immediately.",
                    "Cancel A please.",
                ],
            ),
            (
                False,
                [
                    "Cancel A once the committee agrees.",
                    "Cancel A khi có phê duyệt.",
                    "Cancel A subject to review.",
                    "Cancel A unless rejected.",
                ],
            ),
        ]:
            for text in words:
                t = mode()
                t.step("Ari", "Add A by 2028-01-01.")
                t.step("Ari", text)
                cases.append([mode.__name__, good, text, not t.state["A"]["active"]])
    return cases


if __name__ == "__main__":
    with patch("measure.Tracker", Narrow):
        a = {
            s: summary([run("R", ts) for split, _, ts in streams() if s == split])
            for s in ("dev", "validation")
        }
    print(probe(), [x["horizons"][128] for x in a.values()])
    Path("followup.json").write_bytes(
        (json.dumps([probe(), a], indent=1, ensure_ascii=False) + "\n").encode()
    )
