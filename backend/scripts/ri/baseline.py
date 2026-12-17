"""Frozen baselines. AD4 uses the actual L5 proposal and shared-word construction."""

import re
import sys
import time

from app.intelligence.scope_review import mixed_boundary, signed_phrases
from scripts.ri.dataset import eligible, load, save
from scripts.ri.scoring import score


def baseline(c, method):
    text = "\n".join(c["messages"])
    parts = [text]
    if method == "AD1":
        parts = re.split(r" (?:and|và) |[.;\n]", text, flags=re.I)
    elif method == "AD4":
        # L5's English menu requires exactly one ' and '.
        pair = re.split(" and ", text.rstrip("."), flags=re.I)
        if len(pair) == 2:
            chosen = mixed_boundary(text, *signed_phrases(eligible(c).values()))
            if chosen == "SHARED":
                pair[1] = pair[0].split()[0] + " " + pair[1]
            if chosen:
                parts = pair
    return [dict(text=s.strip()) for s in parts if s.strip()]


def compare(partition, methods):
    if partition not in {"development", "validation"}:
        raise ValueError("Candidate split is reserved")
    cases, labels = load()
    inputs = {c["id"]: c for c in cases if c["partition"] == partition}
    out = {}
    for name, method in methods.items():
        start = time.perf_counter_ns()
        rows = {k: method(c) for k, c in inputs.items()}
        duration = time.perf_counter_ns() - start
        result = score(rows, labels, inputs)
        print(
            name,
            *(
                f"{k}={v:.4f}" if isinstance(v, float) else f"{k}={v}"
                for k, v in result.items()
                if isinstance(v, (int, float))
            ),
        )
        out[name] = dict(metrics=result, outputs=rows, ms=duration / 1e6, calls=0, tokens=0)
    return out


if __name__ == "__main__":
    partition = sys.argv[1]
    save(
        f"runs/{partition}-baseline.json",
        compare(partition, {m: lambda c, m=m: baseline(c, m) for m in ["AD0", "AD1", "AD4"]}),
    )
