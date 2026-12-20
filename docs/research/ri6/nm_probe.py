"""Oracle prefix memory probe. Frozen multilingual vectors. No writes outside this folder."""

import functools
import json
import operator
from collections import defaultdict
from pathlib import Path
from time import perf_counter

import horizon_en
import horizon_mix
import horizon_vi
from dst_ref import snapshots
from neural_encoder import Encoder

MODES = (
    "recent",
    "history",
    "origins",
    "current",
    "creation",
    "context",
    "speaker",
    "graph",
    "join",
)


def graph(key, edges):
    seen = {key}
    stack = [key]
    while stack:
        for nxt in edges.get(stack.pop(), ()):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


def join(key, rows):
    seen = {key}
    while True:
        expanded = seen | {k for source, k in rows if source in seen}
        if expanded == seen:
            return seen
        seen = expanded


def ranking(turn, actor, bank, state, similarities):
    edges = defaultdict(set)
    links = []
    for k, v in state.items():
        if v["dep"]:
            links.append((k, v["dep"]))
            edges[k].add(v["dep"])
    base = {}
    depths = {}
    for k, events in bank.items():
        current = state[k]["rev"]
        choices = {
            "history": events,
            "origins": [
                e
                for e in events
                if e[2] in ("ADD", "UPDATE", "DEPEND", "RESTORE", "CANCEL")
            ],
            "current": [e for e in events if e[1] == current],
            "creation": [e for e in events if e[1] == current or e[2] == "ADD"],
        }
        choices["recent"] = events
        choices["context"] = choices["creation"]
        choices["speaker"] = choices["creation"]
        base[k] = {}
        for mode, items in choices.items():
            q = int(mode == "context")

            def score(e, q=q, mode=mode):
                t, _, _, a = e
                if mode == "recent":
                    return t / turn
                return float(similarities[q, t - 1]) + (
                    0.1 if mode == "speaker" and actor == a else 0
                )

            best = max(items, key=lambda e: (score(e), e[0]))
            base[k][mode] = (score(best), best[0], best[1])
    for k in bank:
        for m, nodes in [("graph", graph(k, edges)), ("join", join(k, links))]:
            if m == "graph":
                depths[k] = sorted(nodes)
            else:
                assert sorted(nodes) == depths[k]
            base[k][m] = (
                max(
                    (base[z]["creation"][0] - (0.1 if z != k else 0), z) for z in nodes
                )[:1]
                + base[k]["creation"][1:]
            )
    ranked = {}
    for m in MODES:
        order = sorted(bank, key=lambda k: (-base[k][m][0], -base[k][m][1], k))
        ranked[m] = [
            [
                k,
                round(base[k][m][0], 7),
                *base[k][m][1:],
                state[k]["rev"],
                state[k]["active"],
            ]
            for k in order
        ]
    assert ranked["graph"] == ranked["join"]
    return ranked, depths


def stream(module, model):
    turns = module.turns()
    marks = module.tags()
    raw = [f"{actor}: {text}" for actor, text, _ in turns]
    # No cross-example attention. Context never extends beyond its own turn.
    vectors = model.encode(raw)
    context = model.encode(
        [raw[i - 1] + "\n" + text if i else text for i, text in enumerate(raw)]
    )
    bank = defaultdict(list)
    state = {}
    rows = []
    oracle = snapshots(turns)
    for n, (actor, _, events) in enumerate(turns, 1):
        scores = (vectors[n - 1], context[n - 1]) @ vectors[: n - 1].T
        ranked, paths = ranking(n, actor, bank, state, scores)
        truth = [e[1] for e in events if e[1]]
        if truth and "indirect" in marks.get(n, []):
            rows.append({"turn": n, "truth": truth, "ranked": ranked, "closure": paths})
        state = next(oracle)
        for op, key, _ in events:
            if key:
                bank[key].append((n, state[key]["rev"], op, actor))
    return rows


def summarize(rows):
    out = {}
    out["n"] = len(rows)
    out["chance"] = sum(
        int(r["truth"][0] in r["closure"]) / max(1, len(r["closure"])) for r in rows
    )
    for m in MODES:
        top = two = ties = stale = active = 0
        for r in rows:
            order = r["ranked"][m]
            if not order:
                continue
            item, value, _, v, head, live = order[0]
            top += item == r["truth"][0]
            two += set(r["truth"]) <= {z[0] for z in order[:2]}
            ties += len(order) > 1 and order[1][1] == value
            stale += v != head
            active += item == r["truth"][0] and live and head == v
        out[m] = [top, two, stale, active, ties]
    return out


if __name__ == "__main__":
    enc = Encoder()
    start = perf_counter()
    rows = {
        k: stream(m, enc)
        for k, m in [("en", horizon_en), ("vi", horizon_vi), ("mix", horizon_mix)]
    }
    timing = {
        "ms": (perf_counter() - start) * 1000,
        "encoding_ms": enc.ms,
        "tokens": enc.tokens,
        "unique": len(enc.cache),
    }
    metrics = {k: summarize(v) for k, v in rows.items()}
    metrics["all"] = summarize(functools.reduce(operator.iadd, rows.values(), []))
    print(metrics["all"], timing)
    Path("nm_results.json").write_bytes(
        (
            json.dumps(
                {"metrics": metrics, "timing": timing, "rows": rows},
                separators=(",", ":"),
            )
            + "\n"
        ).encode()
    )
