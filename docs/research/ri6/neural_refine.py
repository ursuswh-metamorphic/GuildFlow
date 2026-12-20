"""Development-only supervision and context interventions. Never train on evaluation rows."""

from pathlib import Path
from time import perf_counter

import torch

import bench
import transfer
from neural_encoder import Encoder
from neural_patch import Memory, exemplars, head
from neural_run import samples, save, score
from tracker import PASSIVE, reduce_one


def contrast(codes, pairs):
    out = []
    for i, (_, _, actor, op, good, bad) in enumerate(pairs):
        changed = []
        for j, text in enumerate([good, bad]):
            m = Memory()
            assert reduce_one(m.state, "Ari", ["ADD", "Q", "2031-07-01"])
            before = m.state
            event = m.apply(actor, text, codes[2 * i + j][0])
            changed.append([event, before != m.state])
        out.append(
            [
                changed[0][0] == [[op, "Q", "2031-07-21" if op == "UPDATE" else ""]],
                changed[1][1],
            ]
        )
    return out


def main():
    torch.set_num_threads(4)
    dev = [t for t in bench.streams() if t[0] == "dev"]
    extra = [("dev", l, ts) for _, l, ts in transfer.streams()]
    base = exemplars(dev)
    expanded = base + exemplars(extra)
    pairs = [
        s.split("|")
        for s in Path("nc_pairs.txt").read_text(encoding="utf8").splitlines()
    ]
    query = [(a, t) for _, _, ts, _ in samples() for a, t, _ in ts]
    size = len(query)
    query.extend((r[2], x) for r in pairs for x in r[-2:])
    overlap = {t for _, t, _ in expanded} & {t for _, t in query}
    expanded = [row for row in expanded if row[1] not in overlap]
    base = [r for r in base if r[1] not in overlap]
    assert not {t for _, t, _ in base} & {t for _, t in query}
    model = Encoder()
    result = {}
    for label, bank, roles in [
        ("original", base, False),
        ("diverse", expanded, False),
        ("speaker", expanded, True),
    ]:

        def render(a, t, roles=roles):
            return f"{a}: {t}" if roles else t

        x = model.encode([render(a, t) for a, t, _ in bank])
        q = model.encode([render(a, t) for a, t in query])
        y = [c for _, _, c in bank]
        start = perf_counter()
        joint = head(x, y, q)
        support = head(
            x, [any(op not in PASSIVE for op, _, _ in event) for event in y], q
        )
        gated = [
            (e, p)
            if (positive and s >= 0.8) or all(op in PASSIVE for op, _, _ in e)
            else ((), p)
            for (e, p), (positive, s) in zip(joint, support, strict=True)
        ]
        elapsed = (perf_counter() - start) * 1000
        for variant, raw in [("joint", joint), ("gated", gated)]:
            name = label + "_" + variant
            scores = score({"plans": [{name: r} for r in raw[:size]]})[name]
            comparisons = contrast(raw[size:], pairs)
            result[name] = {
                "bank": len(bank),
                "outputs": raw,
                "auxiliary": support,
                "scores": scores,
                "pairs": comparisons,
                "combined_ms": elapsed,
            }
            print(
                name,
                len(bank),
                [
                    (s, round(r["pooled"]["active"]["f1"], 3), r["pooled"]["unsafe"])
                    for s, r in scores.items()
                ],
                sum(x for x, y in comparisons),
                sum(y for x, y in comparisons),
            )
    save(
        "neural_refined",
        {
            "variants": result,
            "usage": [model.tokens, model.ms],
            "removed": len(overlap),
        },
    )


if __name__ == "__main__":
    main()
