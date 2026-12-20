"""Post-freeze neural pointer intervention. No text classification by rules."""

import json
from copy import deepcopy
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from torch import nn

import bench
from dst_ref import snapshots
from neural_encoder import Encoder
from neural_patch import PASSIVE, Memory, reduce_one, spans
from neural_run import samples, save


def features(a, text, v, bank, state, context):
    ids = [m[0] for m in spans(text)[0]]
    out = []
    for j, (k, (initial, recent, turn, actor)) in enumerate(bank.items()):
        attrs = [
            float(k in ids),
            float(bool(ids) and k == ids[0]),
            float(j == 0),
            float(state[k]["active"]),
            float(a in state[k]["votes"]),
            float(actor == a),
        ]
        sims = [
            v @ initial,
            v @ recent,
            context @ initial,
            context @ recent,
            1 / (turn + 1),
        ]
        out.append([*attrs, *sims])
    return out


def rows(data, enc, oracle, plans=None):
    result = []
    for split, lang, ts, tags in data:
        memory = Memory()
        bank = {}
        last = ""
        for n, ((a, text, events), goal) in enumerate(
            zip(ts, snapshots(ts), strict=True), 1
        ):
            v, context = enc.encode([text, last + " " + text])
            before = deepcopy(memory.state)
            f = features(a, text, v, bank, before, context)
            code = None if oracle else next(plans)["operation_first"][0]
            if oracle:
                accepted = events
                for e in events:
                    assert reduce_one(memory.state, a, e)
            else:
                accepted = memory.apply(a, text, code)
            result.append(
                {
                    "split": split,
                    "lang": lang,
                    "n": n,
                    "keys": list(bank),
                    "features": f,
                    "truth": events,
                    "indirect": "indirect" in tags.get(n, []),
                    "base": accepted,
                    "code": code,
                }
            )
            last = text
            bank = {
                k: (first, recent, age + 1, actor)
                for k, (first, recent, age, actor) in bank.items()
            }
            for op, k, _ in accepted:
                if op not in PASSIVE:
                    bank[k] = (bank[k][0] if k in bank else v, v, 0, a)
    return result


def train(data, cols):
    torch.manual_seed(419)
    x = []
    y = []
    for r in data:
        targets = {e[1] for e in r["truth"] if e[0] not in PASSIVE}
        for k, f in zip(r["keys"], r["features"], strict=True):
            x.append(f)
            y.append(float(k in targets))
    model = nn.Sequential(nn.Linear(len(cols), 24), nn.Tanh(), nn.Linear(24, 1))
    opt = torch.optim.AdamW(model.parameters(), lr=0.025)
    x = torch.tensor(np.array(x)[:, cols], dtype=torch.float)
    for _ in range(90):
        loss = nn.functional.binary_cross_entropy_with_logits(
            model(x).flatten(), torch.tensor(y), pos_weight=torch.tensor([5.0])
        )
        opt.zero_grad()
        loss.backward()
        opt.step()
    return model


def rank(data, model, cols):
    out = []
    for r in data:
        keys = r["keys"]
        if keys:
            with torch.no_grad():
                logits = (
                    model(
                        torch.tensor(
                            np.array(r["features"])[:, cols], dtype=torch.float
                        )
                    )
                    .flatten()
                    .tolist()
                )
            order = sorted(range(len(keys)), key=lambda i: logits[i], reverse=True)
        else:
            logits = []
            order = []
        out.append(
            [
                r["lang"],
                r["n"],
                [keys[i] for i in order],
                [round(logits[i], 5) for i in order],
            ]
        )
    return out


def counts(data, pred):
    result = {}
    for r, (_, _, ranked, _) in zip(data, pred, strict=True):
        if not r["indirect"] or r["truth"][0][0] in PASSIVE:
            continue
        k = r["truth"][0][1]
        c = result.setdefault("all", [0, 0, 0, 0])
        for j, val in enumerate((k in ranked[:1], k in ranked[:2], k in ranked, True)):
            c[j] += int(val)
    return result


def main():
    enc = Encoder()
    dev = [(s, l, t, {}) for s, l, t in bench.streams() if s == "dev"]
    long = [r for r in samples() if r[0] == "long"]
    texts = [
        z
        for _, _, ts, _ in dev + long
        for i, (_, text, _) in enumerate(ts)
        for z in [text, (ts[i - 1][1] if i else "") + " " + text]
    ]
    enc.encode(texts)
    start = perf_counter()
    train_rows = rows(dev, enc, True)
    codes = json.loads(Path("neural_plans.json").read_bytes())["plans"]
    out = {}
    for label, is_oracle in [("gold_history", True), ("predicted_history", False)]:
        examples = rows(long, enc, is_oracle, iter(codes))
        out[label] = {}
        for variant, cols in [
            ("structural", list(range(6)) + [10]),
            ("neural", list(range(6, 10))),
            ("combined", list(range(11))),
        ]:
            m = train(train_rows, cols)
            pred = rank(examples, m, cols)
            count = counts(examples, pred)
            print(label, variant, count)
            out[label][variant] = {"count": count, "ranks": pred}
    out["usage"] = [enc.tokens, enc.ms, (perf_counter() - start) * 1000]
    save("neural_ranking", out)


if __name__ == "__main__":
    main()
