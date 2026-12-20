"""Matched neural delta experiment on synthetic dialogues."""

import json
from hashlib import sha256
from pathlib import Path
from time import perf_counter

import bench
import horizon_en
import horizon_mix
import horizon_vi
from dst_ref import snapshots
from e1 import metrics
from neural_encoder import Encoder
from neural_patch import PASSIVE, Memory, exemplars, plans, spans

FRESH = "31d764fa3d591b60919adab40e20ca064a166183a7bbc0fdced65b6d14b96f1b"


def samples():
    if (
        sha256(Path("nb_fresh.py").read_bytes().replace(b"\\r\\n", b"\\n")).hexdigest()
        != FRESH
    ):
        raise ValueError("input drift")
    import nb_fresh

    for name, m in zip(
        ("en", "vi", "mix"), (horizon_en, horizon_vi, horizon_mix), strict=True
    ):
        yield "long", name, m.turns(), m.tags()
    for s, l, ts in nb_fresh.streams():
        yield s, l, ts, {}


def generate():
    encoder = Encoder()
    bank = exemplars(bench.streams())
    train = encoder.encode([text for _, text, _ in bank])
    training_tokens = encoder.tokens
    training_ms = encoder.ms
    data = list(samples())
    # Independent current-message embeddings. No shared attention between examples.
    q = encoder.encode([text for _, _, ts, _ in data for _, text, _ in ts])
    start = perf_counter()
    codes = plans(train, [y for _, _, y in bank], q)
    return {
        "plans": codes,
        "tokens": [training_tokens, encoder.tokens - training_tokens],
        "ms": [training_ms, encoder.ms - training_ms, (perf_counter() - start) * 1000],
    }


def score(payload):
    data = list(samples())
    result = {}
    for arm in payload["plans"][0]:
        streams = {}
        codes = iter(payload["plans"])
        for s, l, ts, tags in data:
            memory = Memory()
            rows = []
            for n, ((actor, text, labels), goal) in enumerate(
                zip(ts, snapshots(ts), strict=True), 1
            ):
                code, conf = next(codes)[arm]
                before = memory.state
                pred = memory.apply(actor, text, code)
                remaining = (before.keys() | memory.state.keys()) - {
                    e[1] for e in labels
                }
                explicit = {m[0] for m in spans(text)[0]}
                ref = (
                    "indirect" in tags.get(n, [])
                    if tags
                    else any(e[1] and e[1] not in explicit for e in labels)
                )
                rows.append(
                    {
                        "n": n,
                        "pred": pred,
                        "gold": labels,
                        "held": not pred,
                        "exact": memory.state == goal,
                        "confidence": conf,
                        "edit": any(e[0] == "UPDATE" for e in labels),
                        "unsafe": all(e[0] in PASSIVE for e in labels)
                        and memory.state != before,
                        "ref": ref and any(e[0] not in PASSIVE for e in labels),
                        "unrelated": len(remaining),
                        "wrong": sorted(
                            k for k in remaining if before.get(k) != memory.state.get(k)
                        ),
                    }
                )
            streams.setdefault(s, {})[l] = {"rows": rows}
        if next(codes, None) is not None:
            raise ValueError("length")
        result[arm] = {}
        for s, d in streams.items():
            r = [row for t in d.values() for row in t["rows"]]
            a = metrics(list(d.values()))
            a["prefix"] = {
                str(h): sum(row["exact"] for row in r if row["n"] <= h) / (len(d) * h)
                for h in [16, 32, 64, 128]
                if all(len(t["rows"]) >= h for t in d.values())
            }
            a["edit"] = [
                sum(row["pred"] == row["gold"] for row in r if row["edit"]),
                sum(row["edit"] for row in r),
            ]
            a["coverage"] = sum(not row["held"] for row in r) / len(r)
            a["confidence_bins"] = []
            for lo, hi in [(0, 0.5), (0.5, 0.8), (0.8, 1.01)]:
                group = [row for row in r if lo <= row["confidence"] < hi]
                a["confidence_bins"].append(
                    [len(group), sum(row["pred"] == row["gold"] for row in group)]
                )
            result[arm][s] = {
                "pooled": a,
                "languages": {l: metrics([v]) for l, v in d.items()},
                "traces": d,
            }
    return result


def save(name, data):
    Path(name + ".json").write_bytes(
        (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    )


if __name__ == "__main__":
    payload = generate()
    save("neural_plans", payload)
    scores = score(payload)
    save("neural_scores", scores)
    print(payload["tokens"], payload["ms"])
    for arm, by in scores.items():
        for s, x in by.items():
            r = x["pooled"]
            print(
                arm,
                s,
                round(r["active"]["f1"], 3),
                round(r["macro"], 3),
                r["edit"],
                r["references"],
                r["unsafe"],
                r["exact"],
                round(r["jga"], 3),
            )
