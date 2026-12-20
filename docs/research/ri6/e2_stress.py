"""Author-crafted after transfer. Is a date actually an instruction?"""

import json
import re
from pathlib import Path

import bench
import transfer
import unseen
from e1 import evaluate, metrics
from grounded import Grounded
from semantic import CHANGE, INTRO, ISO, has
from tracker import Tracker

PAIRS = [
    ("Move A to 2028-04-09.", "The archived target date for A is 2028-04-09."),
    ("Dời A đến 2028-04-09.", "Hạn A trong ảnh là 2028-04-09."),
    ("Reschedule A for 2028-04-09.", "Move A to 2028-04-09 only with board approval."),
    (
        "Chốt lại, đổi hạn A sang 2028-04-09.",
        "Đổi hạn A sang 2028-04-09 chỉ sau lúc duyệt.",
    ),
    ("New ETA for A is 2028-04-09.", "Draft ETA for A is 2028-04-09."),
    ("A sang 2028-04-09 nhé.", "A sang 2028-04-09 là một phương án."),
]


class Directive(Grounded):
    def interpret(self, actor, text):
        result = super().interpret(actor, text)
        if any(e[0] in ("ADD", "UPDATE") for e in result):
            verb = CHANGE + "|" + INTRO
            if not has(verb, text) or has(
                "draft|archived|approval|chỉ sau|trong ảnh|phương án", text
            ):
                return [["CLARIFY", "", ""]]
        return result


def mask(x):
    return (
        re.sub(r"\W+", " ", re.sub(r"\b[A-Z]\b", "ID", re.sub(ISO, "DATE", x)))
        .lower()
        .strip()
    )


def audit():
    known = {
        mask(x)
        for _, _, ts in (*bench.streams(), *transfer.streams())
        for _, x, _ in ts
    }
    collisions = [
        [l, i]
        for _, l, ts in unseen.streams()
        for i, (_, x, _) in enumerate(ts, 1)
        if mask(x) in known
    ]
    rows = []
    for factory in (Tracker, Grounded, Directive):
        for yes, no in PAIRS:
            for label, x in [(True, yes), (False, no)]:
                t = factory("B6")
                t.step("Ari", "Add A by 2028-01-01.")
                result = t.step("Ari", x)[0]
                rows.append(
                    [factory.__name__, label, x, result, t.state["A"]["rev"] != 1]
                )
    extra = evaluate(Directive, unseen.streams())
    frozen = json.loads(Path("e2.json").read_bytes())
    streams = {k: v["scores"]["unseen"] for k, v in frozen.items()}
    streams["Directive"] = extra["unseen"]
    filtered = {
        k: metrics(
            [
                {"rows": [r for r in tr["rows"] if [lang, r["n"]] not in collisions]}
                for lang, tr in obj["traces"].items()
            ]
        )
        for k, obj in streams.items()
    }
    return {"overlap": collisions, "rows": rows, "posthoc": extra, "filtered": filtered}


if __name__ == "__main__":
    result = audit()
    print(result["overlap"])
    for name in ("Tracker", "Grounded", "Directive"):
        print(
            name,
            [
                sum(
                    k == name and g == label and ok for k, g, _, _, ok in result["rows"]
                )
                for label in (True, False)
            ],
        )
    Path("e2_stress.json").write_bytes(
        (json.dumps(result, ensure_ascii=False, indent=1) + "\n").encode()
    )
