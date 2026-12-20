"""Post-nomination probes and frozen benchmark replay. No provider."""

import json
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import challenge
import critic_probe
from extract import predict
from measure import run, streams, summary
from revision import Revised


def grams(text):
    value = re.sub(r"\d{4}-\d\d-\d\d", "DATE", re.sub(r"\b[A-P]\b", "ID", text))
    value = value.lower()
    return {value[i : i + 3] for i in range(len(value) - 2)}


def demo():
    # Operation retrieval only, never use exemplar targets or dates.
    pool = [
        (grams(t), [e[0] for e in ev])
        for s, _, ts in streams()
        if s == "dev"
        for _, t, ev in ts[:16]
    ]
    scores = {}
    for k in (0, 1, 3):
        rows = []
        for s, lang, ts in streams():
            if s != "validation":
                continue
            for a, t, ev in ts:
                x = grams(t)
                nearest = sorted(
                    pool,
                    key=lambda pair: len(x & pair[0]) / len(x | pair[0]),
                    reverse=True,
                )[:k]
                ops = (
                    [e[0] for e in predict(a, t)]
                    if not k
                    else list(
                        Counter(tuple(y) for _, y in nearest).most_common(1)[0][0]
                    )
                )
                rows.append([lang, ops, [e[0] for e in ev]])
        scores[k] = {
            "exact": sum(p == g for _, p, g in rows),
            "total": len(rows),
            "predictions": rows,
        }
    return scores


def main():
    assert (
        sha256(Path("challenge.py").read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        == "9b2839615d0d22becee6b8315006cf8b40eb30735869f14733cab69b9c7d3e4a"
    )
    blind = challenge.probe() + challenge.probe(("R",), Revised)
    for mode in ("B2", "B5", "B6", "R"):
        sub = [r for r in blind if r["mode"] == mode]
        print(
            mode,
            sum(r["control"] and r["changed"] for r in sub),
            [r["pair"] for r in sub if not r["control"] and r["changed"]],
        )
    with patch.object(critic_probe, "Tracker", Revised):
        old = critic_probe.probe()[:12]
        for row in old:
            row["mode"] = "R"
        print(
            "old",
            sum(r["control"] and r["changed"] for r in old),
            sum(not r["control"] and r["changed"] for r in old),
        )
    with patch("measure.Tracker", Revised):
        traces = {
            s: {l: run("R", ts) for part, l, ts in streams() if part == s}
            for s in ("dev", "validation")
        }
    examples = demo()
    print([r["exact"] for r in examples.values()])
    scores = {s: summary(list(group.values())) for s, group in traces.items()}
    Path("comparison.json").write_text(
        json.dumps(
            {
                "blind": blind,
                "old": old,
                "examples": examples,
                "traces": traces,
                "scores": scores,
            },
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    main()
