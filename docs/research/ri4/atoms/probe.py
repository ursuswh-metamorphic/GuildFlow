"""Closed-vocabulary CPU probe. No project data, external model or runtime actions."""

import json
import re
from collections import Counter
from pathlib import Path


# Each fixture supplies a turn and analyst labels. Predictor receives text alone.
# Atom = action, object (literal quantities retained), qualifier, sign, logic.
def fixtures():
    for lang, a, b, obj, c, d, both, choice, bundle, neg in [
        (
            "en",
            "seal",
            "weigh",
            "4 crates",
            "after inspection",
            "by monday",
            "and",
            "or",
            "together",
            "never",
        ),
        (
            "vi",
            "đếm",
            "xếp",
            "3 thùng",
            "nếu đủ hàng",
            "trước thứ hai",
            "và",
            "hoặc",
            "cùng lúc",
            "đừng",
        ),
        (
            "mix",
            "scan",
            "label",
            "5 kiện",
            "unless wet",
            "trước noon",
            "và",
            "or",
            "together",
            "không",
        ),
    ]:
        stem = f"{a} {both} {b} {obj}"
        left = [a, obj, c, "+", "AND"]
        right = [b, obj, c, "+", "AND"]
        for typ, text, y in [
            ("shared", f"{stem} {c}", [left, right]),
            (
                "choice",
                f"{a} {choice} {b} {obj} {c}",
                [[f"{a} {choice} {b}", obj, c, "+", "OR"]],
            ),
            (
                "bundle",
                f"{stem} {bundle} {c}",
                [[f"{a} {both} {b}", obj, c, "+", "BUNDLE"]],
            ),
            ("negative", f"{neg} {a} {obj} {c}", [[a, obj, c, "-", "SINGLE"]]),
            (
                "separate",
                f"{a} {obj} {c} {both} {neg} {b} {obj} {d}",
                [left, [b, obj, d, "-", "AND"]],
            ),
            (
                "local",
                f"{a} {obj} {both} {b} {obj} {d}",
                [[a, obj, "", "+", "AND"], [b, obj, d, "+", "AND"]],
            ),
            (
                "nested",
                f"{stem} {c} {both} {d}",
                [[x, obj, f"{c} {both} {d}", "+", "AND"] for x in (a, b)],
            ),
            ("prefix", f"{c}, {stem}", [left, right]),
        ]:
            yield {"lang": lang, "kind": typ, "text": text, "gold": y}


QUAL = r" (?:after|by|nếu|trước|unless) "
BUNDLE = r" (?:together|cùng lúc)$"
JOIN = r" (?:và|and|hoặc|or) "


def basic(text):
    negative = re.match(r"(never|đừng|không) ", text)
    text = text[negative.end() :] if negative else text
    sep = re.search(QUAL, text)
    body, q = (text[: sep.start()], text[sep.start() + 1 :]) if sep else (text, "")
    body = re.sub(BUNDLE, "", body)
    verb, _, obj = body.partition(" ")
    return [verb, obj, q, "-" if negative else "+", "SINGLE"]


def predict(text, mode):
    if mode == "whole":
        return [basic(text)]
    matches = list(re.finditer(JOIN, text))
    if not matches:
        return [basic(text)]
    if mode == "split":
        return [basic(s)[:4] + ["AND"] for s in re.split(JOIN, text)]
    prefix = ""
    if mode == "local" and "," in text:
        prefix, text = text.split(", ", 1)
    left, link, right = re.split("(" + JOIN + ")", text, maxsplit=1)
    l, r = basic(left), basic(right)
    if link.strip() in ("hoặc", "or") or re.search(BUNDLE, re.split(QUAL, right, 1)[0]):
        return [
            [
                left + link + r[0],
                r[1],
                r[2],
                r[3],
                "OR" if link.strip() in ("hoặc", "or") else "BUNDLE",
            ]
        ]
    shared = not l[1]
    if shared:
        l[1] = r[1]
    if mode != "typed":
        if shared or mode == "global":
            l[2] = l[2] or r[2]
        if prefix:
            l[2] = r[2] = prefix
    return [x[:4] + ["AND"] for x in (l, r)]


def stats(data, mode):
    counts = Counter()
    for row in data:
        y = row["gold"]
        p = row[mode]

        def keys(atoms, n):
            return Counter(tuple(a[:n]) for a in atoms)

        counts.update(
            gold=len(y),
            pred=len(p),
            heads=(keys(y, 2) & keys(p, 2)).total(),
            exact=(keys(y, 5) & keys(p, 5)).total(),
            all_correct=int(keys(y, 5) == keys(p, 5)),
            turns=1,
        )
    return dict(
        counts, f1=round(2 * counts["exact"] / (counts["gold"] + counts["pred"]), 4)
    )


def run():
    rows = list(fixtures())
    modes = ["whole", "split", "typed", "global", "local"]
    for r in rows:
        for mode in modes:
            r[mode] = predict(r["text"], mode)
    stress = [
        {
            "text": "back up 4 files and delete 2 drafts",
            "gold": [
                ["back up", "4 files", "", "+", "AND"],
                ["delete", "2 drafts", "", "+", "AND"],
            ],
        },
        {
            "text": "gỡ bỏ 3 ảnh nếu khách từ chối",
            "gold": [["gỡ bỏ", "3 ảnh", "nếu khách từ chối", "+", "SINGLE"]],
        },
        {
            "text": "copy 2 bản if legal and finance agree",
            "gold": [["copy", "2 bản", "if legal and finance agree", "+", "SINGLE"]],
        },
        {
            "text": "do not share 9 links before approval",
            "gold": [["share", "9 links", "before approval", "-", "SINGLE"]],
        },
        {
            "text": "không tải 2 tệp trừ khi có quyền",
            "gold": [["tải", "2 tệp", "trừ khi có quyền", "-", "SINGLE"]],
        },
        {
            "text": "sort và send 7 ảnh by noon",
            "gold": [
                ["sort", "7 ảnh", "by noon", "+", "AND"],
                ["send", "7 ảnh", "by noon", "+", "AND"],
            ],
        },
    ]
    for r in stress:
        for mode in modes:
            r[mode] = predict(r["text"], mode)
    stress_scores = {m: stats(stress, m) for m in modes}
    print(stress_scores)
    summary = {m: stats(rows, m) for m in modes}
    # Inject coherent semantic errors into copied labels to challenge naive tests.
    attacks = []
    for j, r in enumerate(rows):
        for k, new in [
            (1, re.sub(r"\d+", "99", r["gold"][0][1])),
            (2, ""),
            (3, "+" if r["gold"][0][3] == "-" else "-"),
            (4, "OR" if r["gold"][0][4] != "OR" else "AND"),
        ]:
            a = r["gold"][0].copy()
            if new == a[k]:
                continue
            a[k] = new
            attacks.append(
                {
                    "row": j,
                    "field": k,
                    "literal": all(s in r["text"] for s in a[:3]),
                    "unchangedHead": a[:2] == r["gold"][0][:2],
                }
            )
    print(summary)
    print(
        len(attacks),
        sum(x["literal"] for x in attacks),
        sum(x["unchangedHead"] for x in attacks),
    )
    Path(__file__).with_name("results.json").write_bytes(
        (
            json.dumps(
                {
                    "summary": summary,
                    "stress": stress,
                    "stress_scores": stress_scores,
                    "rows": rows,
                    "attacks": attacks,
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n"
        ).encode()
    )


if __name__ == "__main__":
    run()
