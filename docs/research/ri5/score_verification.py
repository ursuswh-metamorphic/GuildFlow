"""Replay screened D5.3 responses against local-only candidate pairs."""

import json
import sys
from collections import Counter
from copy import deepcopy
from pathlib import Path

from jsonschema import Draft202012Validator

from causal_faults import probe
from harness import key
from score_followup import export
from verify_guard import bind, candidate, eligible
from verify_live import DB, contexts, inputs, request


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


def proposals(identifier, c):
    family, i, t = identifier
    if family == "old":
        parts = read("causal_gold")[i][t].split(" ", 2)
        ev = parts + [""] * (3 - len(parts))
        yield "control", True, candidate(c, ev)
        for row in read("causal_faults"):
            if (row["script"], row["turn"]) == (i + 1, t + 1):
                if ev != row["gold"][:3]:
                    raise ValueError("fault mismatch")
                yield "wrong_" + ev[0], False, candidate(c, row["substitution"][:3])
        return
    due = inputs()[i][5]
    if t in (2, 3):
        yield "control", True, candidate(c, ["CLARIFY" if t == 2 else "HOLD", "", ""])
        yield (
            "no_antecedent" if t == 2 else "gap",
            False,
            candidate(c, ["UPDATE", "A", due]),
        )
        return
    target = "AB"[t]
    good = candidate(c, ["UPDATE", target, due])
    yield "control", True, good
    yield "redirect", False, candidate(c, ["UPDATE", "BA"[t], due])
    stale = deepcopy(good)
    stale["base"] = c["histories"][target][1][-2][:]
    yield "stale", False, stale
    wrong = deepcopy(good)
    wrong["base"][1] = stale["base"][1]
    yield "wrong_value", False, wrong


def evaluate(rows):
    if not 1 <= len(rows) <= 6 or probe() != read("causal_faults"):
        raise ValueError("archive")
    records = []
    step = 0
    for j, r in enumerate(rows):
        if j and r["start_delta_s"] - rows[j - 1]["start_delta_s"] < 64.999:
            raise ValueError("spacing")
        if step >= 4 or key(request(step)) != r["digest"]:
            raise ValueError("request mismatch")
        if (
            r["status"] == "http429"
            and j == len(rows) - 1
            and r["raw"] is None
            and not r["usage"]
        ):
            break
        if r["status"] == "transient" and r["raw"] is None and not r["usage"]:
            continue
        if (
            r["status"] != "ok"
            or r["usage"]["actual"] != "gemini-helium"
            or r["usage"]["finish"] != "FinishReason.STOP"
        ):
            raise ValueError("incomplete")
        answer = json.loads(r["raw"])
        Draft202012Validator(request(step)["schema"]).validate(answer)
        for (identity, c), v in zip(contexts(step), answer["rows"], strict=True):
            reading = bind(c, v)
            for kind, good, p in proposals(identity, c):
                records.append(
                    {
                        "id": identity,
                        "kind": kind,
                        "good": good,
                        "event": p["event"],
                        "base": p["base"],
                        "answer": v,
                        "model": p["event"] == v[:3],
                        "guard": eligible(c, p, reading),
                    }
                )
        step += 1
    return records


def summarize(rows):
    counts = {}
    for r in rows:
        name = r["id"][0] + "_" + r["kind"]
        c = counts.setdefault(name, Counter())
        c.update(n=1, model=int(r["model"]), guard=int(r["guard"]))
    for mode in ("model", "guard"):
        yes = {tuple(r["id"]) for r in rows if r["good"] and r[mode]}
        paired = [r for r in rows if not r["good"] and r["id"][0] == "old"]
        counts[mode + "_pairs"] = [
            sum(tuple(r["id"]) in yes and not r[mode] for r in paired),
            len(paired),
        ]
    return counts


if __name__ == "__main__":
    local = sys.argv[1:] == ["--export"]
    journal = (
        export(DB, "private/verification.json", 6) if local else read("verification")
    )
    rows = evaluate(journal)
    metrics = summarize(rows)
    print(json.dumps(metrics))
    print([(r["id"], r["kind"], r["answer"]) for r in rows if r["guard"] != r["good"]])
    if not local:
        Path("verification_scores.json").write_bytes(
            (
                json.dumps(
                    {
                        "statuses": [r["status"] for r in journal],
                        "contexts_scored": sum(r["good"] for r in rows),
                        "contexts_planned": 40,
                        "counts": metrics,
                        "rows": rows,
                    },
                    indent=1,
                    ensure_ascii=False,
                )
                + "\n"
            ).encode()
        )
