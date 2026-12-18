"""Dev only. Fix B2 predicted prefix, intervene on delay and history selector."""

import json
import time
from pathlib import Path

import engine as e


def context(d, trace, n, view):
    turns = d["turns"]
    s = {}
    edges = {}
    for i, row in enumerate(trace[:-1]):
        event = row["event"]
        if row["valid"] and event["op"] in ("REPLACE", "UPDATE"):
            edges[event["target"]] = i
        s = e.step(s, turns[i], i, event)
    padding = [
        {
            "speaker": turns[j % len(turns)]["speaker"],
            "text": f"Office temperature {j + 1}: {20 + j % 5} C.",
        }
        for j in range(n - len(turns))
    ]
    temp = {"turns": turns[:-1] + padding + turns[-1:], "state": s, "edges": edges}
    mode = {"full": "B2", "flat": "B3", "graph": "H2", "none": "B2", "origin": "H2"}[
        view
    ]
    if view == "origin":
        temp["edges"] = {}
    q = e.make(temp, n - 1, mode)
    if view == "none":
        q["earlier"] = []
    return q


def run():
    docs = json.loads(Path("dev.json").read_bytes())
    saved = json.loads(Path("dev-B2.json").read_bytes())
    out = {}
    start = time.perf_counter()
    for n in (8, 16, 32, 64):
        seen = {}
        for view in ("full", "flat", "graph", "origin", "none"):
            batch = [
                (e.spec("B2"), context(d, saved["rows"][str(i)], n, view))
                for i, d in enumerate(docs)
            ]
            k = e.m.encode(batch)
            name = f"{n}-{view}"
            if k in seen:
                out[name] = {"reuse": seen[k]}
            else:
                seen[k] = name
                out[name] = {"calls": e.m.generate(batch, 240, "[")}
            print(name, round(time.perf_counter() - start, 1), flush=True)
    with Path("delay.json").open("x") as f:
        json.dump(out, f)


def evaluate(root, docs):
    from evaluate import event_key

    runs = json.loads(Path(root, "delay.json").read_bytes())
    saved = json.loads(Path(root, "dev-B2.json").read_bytes())
    summaries = {}
    for name, row in runs.items():
        n, view = name.split("-")
        n = int(n)
        hits = states = targets = 0
        for i, (d, call) in enumerate(
            zip(docs, runs[row.get("reuse", name)]["calls"], strict=True)
        ):
            gold = {}
            for j, t in enumerate(d["turns"]):
                source = {k: t[k] for k in ("speaker", "text")}
                event = {k: t[k] for k in ("op", "items", "target")}
                gold = e.step(gold, source, j, event)
            inp = {
                "turns": [{k: t[k] for k in ("speaker", "text")} for t in d["turns"]]
            }
            state = context(inp, saved["rows"][str(i)], n, view)["LIVE"]
            proposal = e.decode(call["raw"], state, "B2")
            ok = e.valid(state, source, n - 1, proposal)
            if ok:
                hits += event_key(proposal) == event_key(event)
                targets += proposal["target"] == event["target"]
            states += e.step(state, source, n - 1, proposal) == gold
        summaries[name] = [hits, states, targets]
    return summaries
