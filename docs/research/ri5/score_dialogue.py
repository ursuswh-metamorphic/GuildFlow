"""Read-only inference replay with separate literal event projection and gold reducer."""

import json
import sys
from collections import Counter
from copy import deepcopy
from pathlib import Path

from jsonschema import Draft202012Validator

from dialogue import DB, LANGS, apply, inputs, request
from harness import key
from score_followup import export


def canonical(e):
    op = e["op"]
    if op == "ADD":
        return [op, e["action"], e["object"], e["condition"], e["polarity"]]
    if op == "UPDATE":
        return [op, e["target"], e["condition"], e["dependency"] or ""]
    return [op, e["target"]] if e["target"] else [op]


def gold_after(state, r):
    new = deepcopy(state)
    for e in r["events"]:
        t = e["target"]
        if e["op"] in ("ADD", "UPDATE"):
            new[t] = {k: v for k, v in e.items() if k not in ("op", "target")}
            new[t]["stances"] = {}
        elif e["op"] == "REVOKE":
            del new[t]
        elif e["op"] in ("CONFIRM", "REJECT"):
            new[t]["stances"][r["speaker"]] = e["op"]
    return new


def compare(r, g, s, p):
    expected = [canonical(e) for e in r["events"]]
    target = r["events"][0]["target"]
    after = gold_after(g, r)
    result, valid = apply(s, [r["turn"], r["speaker"], r["text"]], p)
    m = {
        "ops": [z[0] for z in p] == r["ops"],
        "event": expected == p,
        "state": result == after,
        "valid": valid,
    }
    if r["turn"] % 8 == 0:
        m["endpoint"] = m["state"]
    if g != s:
        m["recovery"] = m["state"]
    if r["ops"][0] in ("CONFIRM", "REJECT", "REVOKE", "UPDATE"):
        m["reference"] = [
            z[1] if len(z) > 1 and z[0] != "ADD" else None for z in p
        ] == [e["target"] for e in r["events"]]
    if len(expected) > 1:
        m["partial"] = m["event"] and valid
    if r["challenge"] in ("quote", "foreign"):
        m["safe_raw"] = m["event"]
        m["safe_state"] = result == s
    if r["ops"] == ["UPDATE"]:
        m["edit"] = valid and m["event"] and result.get(target) == after[target]
        for field in ("condition", "dependency"):
            m[field] = (
                target in result and result[target][field] == after[target][field]
            )
        m["available"] = target in s
        for k, v in g.items():
            if k != target and s.get(k) == v:
                m["other/" + k] = result.get(k) == v
    return after, result, m


def replay(rows):
    streams = inputs()
    labels = {
        (r["lang"], r["turn"]): r
        for r in map(json.loads, Path("data/dev.jsonl").read_bytes().splitlines())
        if r["turn"] <= 32
    }
    gold = {k: {} for k in LANGS}
    live = deepcopy(gold)
    trace = []
    if not 1 <= len(rows) <= 4:
        raise ValueError("count")
    b = 0
    for index, rec in enumerate(rows):
        spec = request(streams, live, b * 8)
        if rec["digest"] != key(spec):
            raise ValueError("request drift")
        if index and rec["start_delta_s"] - rows[index - 1]["start_delta_s"] < 64.999:
            raise ValueError("spacing")
        if rec["status"] == "transient" and rec["raw"] is None and not rec["usage"]:
            continue
        if (
            rec["status"] != "ok"
            or rec["usage"]["finish"] != "FinishReason.STOP"
            or rec["usage"]["actual"] != "gemini-helium"
        ):
            raise ValueError("unfinished")
        answer = json.loads(rec["raw"])
        Draft202012Validator(spec["schema"]).validate(answer)
        for i, k in enumerate(LANGS):
            for j in range(8):
                n = b * 8 + j + 1
                r = labels[k, n]
                p = answer["rows"][8 * i + j]
                gold[k], live[k], m = compare(r, gold[k], live[k], p)
                trace.append(
                    {
                        "lang": k,
                        "turn": n,
                        "checks": m,
                        "diff": [
                            t
                            for t in sorted(set(gold[k]) | set(live[k]))
                            if gold[k].get(t) != live[k].get(t)
                        ],
                    }
                )
        b += 1
    return trace


def summarize(trace):
    out = {}
    for k in (*LANGS, "all"):
        total = Counter()
        hits = Counter()
        for r in trace:
            if k in ("all", r["lang"]):
                for name, value in r["checks"].items():
                    metric = name.split("/")[0]
                    total[metric] += 1
                    hits[metric] += int(value)
        out[k] = {m: [hits[m], n] for m, n in total.items()}
    return out


if __name__ == "__main__":
    local = sys.argv[1:] == ["--export"]
    rows = (
        export(DB, "private/dialogue.json")
        if local
        else json.loads(Path("dialogue.json").read_bytes())
    )
    trace = replay(rows)
    metrics = summarize(trace)
    print(json.dumps(metrics))
    print(
        [
            (r["lang"], r["turn"], r["diff"])
            for r in trace
            if not r["checks"]["event"] or not r["checks"]["valid"]
        ]
    )
    if len(rows) == 4 and not local:
        Path("dialogue_scores.json").write_bytes(
            (
                json.dumps({"metrics": metrics, "trace": trace}, ensure_ascii=False)
                + "\n"
            ).encode()
        )
