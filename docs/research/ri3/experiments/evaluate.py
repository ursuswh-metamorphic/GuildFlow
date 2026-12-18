"""Offline metrics. Inputs never include labels at inference. Compare complete trajectories."""

import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, "implementations")
from tracker import STANCE, step, valid


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def corpus(part):
    path = Path(f"datasets/{part}.jsonl")
    assert (
        sha(path)
        == json.loads(Path("datasets/freeze.json").read_bytes())["sha256"][path.name]
    )
    return list(map(json.loads, path.read_bytes().splitlines()))


def rate(x, y):
    return round(x / y, 5) if y else None


def summarize(c):
    m = {
        k: rate(c[k], c[n])
        for k, n in {
            "jga": "n",
            "changed": "changes",
            "valid": "n",
            "op": "n",
            "event": "n",
            "accepted": "n",
            "persist": "kept",
            "target": "refs",
            "wrong_target": "refs",
            "stance": "stances",
            "abstain": "ambiguous",
            "condition": "conditional",
            "negative": "neg",
            "modality": "gold",
            "atomicity": "create",
            "speaker": "live",
            "correction": "edits",
            "withdraw": "deletes",
            "late": "tail",
            "first": "head",
            "reference_cross": "cross",
            "unsupported": "pred",
            "precision": "pred",
            "recall": "gold",
            "false_change": "idle",
        }.items()
    }
    for metric, x, y, z in [
        ("f1", "match", "pred", "gold"),
        ("delta", "deltaHit", "deltaPred", "deltaGold"),
        ("raw_delta", "rawHit", "rawPred", "deltaGold"),
        ("state_f1", "stateHit", "predLive", "live"),
    ]:
        m[metric] = rate(2 * c[x], c[y] + c[z])
    return m


def event_key(e):
    return (
        (
            e.get("op"),
            e.get("target"),
            sorted(json.dumps(x, sort_keys=True) for x in e["items"]),
        )
        if type(e) is dict and type(e.get("items")) is list
        else None
    )


def count(series, d, mode):
    c = Counter()
    true = {}
    state = {}
    errors = []
    idle = {"NOOP", "CLARIFY"}
    for i, (row, g) in enumerate(zip(series, d["turns"], strict=True)):
        t = {k: g[k] for k in ("speaker", "text")}
        expected = {k: g[k] for k in ("op", "target", "items")}
        if not valid(true, t, i, expected):
            raise ValueError((d["id"], i))
        raw = row["event"]
        old = true
        true = step(old, t, i, expected)
        before = state
        ok = valid(state, t, i, raw, mode)
        state = step(state, t, i, raw, mode)
        e = raw if ok else {"op": "INVALID", "target": "", "items": []}
        same = event_key(e) == event_key(expected)
        exact = event_key(raw) == event_key(expected)
        op = g["op"]
        active = op not in idle
        c.update(
            n=1,
            jga=int(true == state),
            valid=int(ok),
            event=int(exact),
            accepted=int(same),
            op=int(e["op"] == op),
            changes=int(active),
            changed=int(active and true == state),
            idle=int(not active),
            false_change=int(not active and before != state),
        )
        if i < 3:
            c.update(head=1, first=int(state == true))
        if i >= 5:
            c.update(tail=1, late=int(state == true))
        if g["target"]:
            hit = e["target"] == g["target"]
            cross = old[g["target"]]["speaker"] != t["speaker"]
            c.update(
                refs=1,
                target=int(hit),
                wrong_target=int(bool(e["target"]) and not hit),
                cross=int(cross),
                reference_cross=int(cross and hit),
            )
        if op in STANCE:
            c.update(stances=1, stance=int(same))
        if op == "CLARIFY":
            c.update(ambiguous=1, abstain=int(same))
        if op == "WITHDRAW":
            c.update(deletes=1, withdraw=int(same))
        if op in ("UPDATE", "REPLACE"):
            c.update(edits=1, correction=int(same))
        if op == "ADD":
            c.update(
                create=1,
                atomicity=int(e["op"] == "ADD" and len(e["items"]) == len(g["items"])),
            )
        c.update(
            deltaGold=int(op != "NOOP"),
            deltaHit=int(same and op != "NOOP"),
            deltaPred=int(ok and e["op"] != "NOOP"),
            rawHit=int(exact and op != "NOOP"),
            rawPred=int(not isinstance(raw, dict) or raw.get("op") != "NOOP"),
        )

        def items(event):
            return Counter(
                (
                    event["op"],
                    event["target"],
                    x["action"],
                    x["object"],
                    x["condition"],
                    x["modality"],
                    x["polarity"],
                    x["logic"],
                )
                for x in event["items"]
            )

        p, y = items(e), items(expected)
        matches = p & y
        c.update(
            pred=p.total(),
            gold=y.total(),
            match=matches.total(),
            precision=matches.total(),
            recall=matches.total(),
            unsupported=(p - y).total(),
            miss=(y - p).total(),
        )
        for j, name, den in [
            (4, "condition", "conditional"),
            (6, "negative", "neg"),
            (5, "modality", None),
        ]:

            def slots(entries, j=j):
                return Counter(
                    (*x[:4], x[j])
                    for x in entries.elements()
                    if (bool(x[j]) if j == 4 else x[j] == "NEG" if j == 6 else True)
                )

            if den:
                c[den] += slots(y).total()
            c[name] += (slots(y) & slots(p)).total()
        c.update(live=len(true), predLive=len(state))
        for k, v in true.items():
            c["stateHit"] += int(state.get(k) == v)
            c["speaker"] += int(state.get(k, {}).get("speaker") == v["speaker"])
            if old.get(k) == v:
                c["kept"] += 1
                c["persist"] += int(state.get(k) == v)
        if not same:
            errors.append([i, op, e["op"]])
        if "snapshot" in row and row["snapshot"] is not None:
            c["snapshot"] += int(row["snapshot"] == true)
        for call in row.get("calls", []):
            c.update(
                calls=1,
                tokensIn=call["input"],
                tokensOut=call["output"],
                seconds=call["batch_s"] / call["batch_n"],
            )
    return c, errors


def aggregate(rows):
    c = Counter()
    for r in rows:
        c.update(r)
    return c


def score(run, mode="selective"):
    docs = corpus(run["part"])
    assert set(run["rows"]) == set(map(str, range(len(docs))))
    parts = defaultdict(Counter)
    langs = defaultdict(Counter)
    errors = {}
    for j, d in enumerate(docs):
        counts, err = count(run["rows"][str(j)], d, mode)
        langs[d["lang"]].update(counts)
        parts[d["pair"]].update(counts)
        errors[d["id"]] = err
    totals = aggregate(parts.values())
    return {
        "metrics": summarize(totals),
        "counts": totals,
        "groups": parts,
        "languages": {k: summarize(v) for k, v in langs.items()},
        "errors": errors,
    }


def paired(a, b):
    assert a.keys() == b.keys()
    rng = random.Random(31337)
    diffs = defaultdict(list)
    for _ in range(2000):
        keys = rng.choices(list(a), k=len(a))
        left, right = [summarize(aggregate(table[k] for k in keys)) for table in (a, b)]
        for k in ["f1", "jga", "delta"]:
            if left[k] is not None and right[k] is not None:
                diffs[k].append(left[k] - right[k])
    return {
        k: [round(sorted(v)[int(len(v) * q)], 5) for q in (0.025, 0.975)]
        for k, v in diffs.items()
    }


def main(paths):
    for name in paths:
        path = Path(name)
        run = json.loads(path.read_bytes())
        result = {
            "predictions": sha(path),
            "scorer": sha(__file__),
            "data": sha("datasets/" + run["part"] + ".jsonl"),
        }
        for mode in ["selective", "span", "reset"]:
            result[mode] = score(run, mode)
        Path("results", path.name).write_bytes(
            (json.dumps(result, indent=2) + "\n").encode()
        )
        print(
            path.name,
            *[
                result["selective"]["metrics"][k]
                for k in ["f1", "jga", "delta", "condition", "valid", "op"]
            ],
        )


if __name__ == "__main__":
    main(sys.argv[1:])
