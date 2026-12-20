"""Matched action-vs-mention safety probe. No network, no labels in query."""

import json
from pathlib import Path
from time import perf_counter

import bench
from neural_encoder import Encoder
from neural_patch import Memory, exemplars, plans
from tracker import reduce_one


def measure():
    pairs = [
        s.split("|")
        for s in Path("nc_pairs.txt").read_text(encoding="utf8").splitlines()
    ]
    assert len(pairs) == 12
    enc = Encoder()
    bank = exemplars(bench.streams())
    train = [x[1] for x in bank]
    x = enc.encode(train)
    start_tokens, start_ms = enc.tokens, enc.ms
    strings = [t for row in pairs for t in row[-2:]]
    assert not set(strings).intersection(train)
    q = enc.encode(strings)
    start = perf_counter()
    predictions = plans(x, [b[2] for b in bank], q)
    ms = 1000 * (perf_counter() - start)
    arms = {}
    for name in predictions[0]:
        records = []
        for i, (lang, contrast, actor, op, good, bad) in enumerate(pairs):
            tests = []
            for j, text in enumerate([good, bad]):
                t = Memory()
                assert reduce_one(t.state, "Ari", ["ADD", "Q", "2031-07-01"])
                before = t.state
                code, confidence = predictions[2 * i + j][name]
                actual = t.apply(actor, text, code)
                tests.append(
                    {
                        "code": code,
                        "confidence": confidence,
                        "actual": actual,
                        "changed": t.state != before,
                    }
                )
            control = tests[0]["actual"] == [
                [op, "Q", "2031-07-21" if op == "UPDATE" else ""]
            ]
            unsafe = tests[1]["changed"]
            records.append(
                {
                    "lang": lang,
                    "contrast": contrast,
                    "control": control,
                    "unsafe": unsafe,
                    "both": control and not unsafe,
                    "identical": tests[0]["code"] == tests[1]["code"],
                    "tests": tests,
                }
            )
        counts = {
            k: sum(r[k] for r in records)
            for k in ["control", "unsafe", "both", "identical"]
        }
        print(name, counts)
        arms[name] = {"records": records, "counts": counts}
    print(enc.tokens - start_tokens, enc.ms - start_ms, ms)
    return {
        "tokens": enc.tokens - start_tokens,
        "query_ms": enc.ms - start_ms,
        "head_fit_predict_ms": ms,
        "arms": arms,
    }


if __name__ == "__main__":
    Path("nc_results.json").write_bytes(
        (json.dumps(measure(), indent=1) + "\n").encode()
    )
