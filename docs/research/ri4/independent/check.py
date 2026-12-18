"""Agent H independent diagnostic. Run from docs/research/ri4. No held-out files."""

import json
import os
import sys
from pathlib import Path

root = Path.cwd()
sys.path[:0] = [str(root), str(root.parent / "ri3/implementations")]
os.chdir(root.parent / "ri3")
from tracker import step, valid

import engine

os.chdir(root)
import oracle
import score


def challenge():
    base = engine.decode(
        '[2,["send","cards","by tuesday","MUST","POS","SINGLE"]]', {}, "B2"
    )
    state = step({}, {"speaker": "Alice", "text": "Send cards by Tuesday."}, 0, base)
    state = step(
        state,
        {"speaker": "Bob", "text": "I disagree."},
        1,
        engine.decode('[7,"0:0"]', state, "H5"),
    )
    assert state["0:0"]["stances"] == {"Bob": "CONTEST"}
    probes = [
        ("No change.", {"condition": "by tuesday"}),
        ("No change.", {"polarity": "NEG"}),
        ("We dropped nothing.", {"condition": ""}),
        ("Drop the deadline.", {"condition": ""}),
        ("Keep the deadline.", {"condition": ""}),
        ("No change.", {"condition": "by friday"}),
    ]
    for msg, patch in probes:
        text = {"speaker": "Alice", "text": msg}
        e = engine.decode(json.dumps([3, "0:0", patch]), state, "H5")
        guard = engine.review(e, text, state)
        accept = guard and valid(state, text, 2, e)
        print(
            msg,
            patch,
            "accepted",
            accept,
            "lost stance",
            accept and not step(state, text, 2, e)["0:0"]["stances"],
        )


def check():
    saved = score.read("oracle.json")
    for split in ("dev", "val"):
        old = list(
            map(
                json.loads,
                Path(f"../ri3/datasets/{split}.jsonl").read_bytes().splitlines(),
            )
        )
        traces = score.read(f"../ri3/predictions/{split}-compact.json")["rows"]
        for mode, totals in saved[split].items():
            rows = [oracle.simulate(d, traces[str(i)], mode) for i, d in enumerate(old)]
            assert tuple(map(sum, zip(*rows, strict=True))) == tuple(totals.values())
        print(split, len(saved[split]), "oracle rows reproduced")
        if split == "val" and not Path("val-lock.json").exists():
            continue
        docs = score.rows(split)
        inputs = list(
            map(
                json.loads, Path(f"data/inputs/{split}.jsonl").read_bytes().splitlines()
            )
        )
        assert inputs == [
            {
                "id": d["id"],
                "turns": [{k: t[k] for k in ("speaker", "text")} for t in d["turns"]],
            }
            for d in docs
        ]
        for path in sorted(Path("runs").glob(f"{split}-*.json")):
            run = score.read(path)
            mode = run["mode"]
            for i, doc in enumerate(inputs):
                live = {}
                for j, (t, row) in enumerate(
                    zip(doc["turns"], run["rows"][str(i)], strict=True)
                ):
                    (call,) = row["calls"]
                    e = engine.route(
                        engine.decode(call["raw"], live, mode), live, t, j, mode
                    )
                    rejected = mode in ("H4", "H5") and not engine.review(e, t, live)
                    if rejected:
                        e = {}
                    assert (
                        e == row["event"]
                        and rejected == row["rejected"]
                        and row["valid"] == valid(live, t, j, e)
                    )
                    live = step(live, t, j, e)
            result = score.assess(path, docs)
            if Path(f"results/{split}.json").exists():
                assert result in score.read(f"results/{split}.json")
            print(path, "decode and trajectory replay passed")


def contrast():
    from collections import Counter

    for split in ("dev", "val"):
        if split == "val" and not Path("val-lock.json").exists():
            continue
        measures = Counter()
        for d in score.rows(split):
            live, edges = {}, {}
            before = []
            for i, t in enumerate(d["turns"]):
                msg = {k: t[k] for k in ("speaker", "text")}
                event = {k: t[k] for k in ("op", "target", "items")}
                q = {"earlier": before, "LAST": msg, "LIVE": live}
                reference = engine.rank(q, edges, True)
                wordset = engine.m.lexical(msg["text"])
                flat = [len(wordset & engine.m.lexical(x["text"])) for x in before]
                for key, row in live.items():
                    bonus = len(
                        wordset & engine.m.lexical(row["object"] + " " + row["action"])
                    ) + (row["speaker"] == msg["speaker"])
                    flat[int(key.split(":")[0])] += bonus
                    if key in edges:
                        flat[edges[key]] += bonus
                assert reference == sorted(
                    sorted(range(i), key=lambda j: (flat[j], j), reverse=True)[:2]
                )
                measures["turns"] += 1
                measures["vsLexical"] += reference != engine.rank(q, {}, False)
                measures["vsNoLatest"] += reference != engine.rank(q, {}, True)
                if t["op"] in ("UPDATE", "REPLACE"):
                    edges[event["target"]] = i
                live = step(live, msg, i, event)
                before.append(msg)
        print(split, dict(measures))


if __name__ == "__main__":
    check()
    challenge()

    contrast()
