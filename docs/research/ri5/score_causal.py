"""Score frozen D5.2 from public synthetic predictions, with an independent gold reducer."""

import json
import sqlite3
import sys
from contextlib import closing
from copy import deepcopy
from pathlib import Path

from jsonschema import Draft202012Validator

from causal import DB, build, initial, scripts, transition
from harness import key
from score_followup import export


def expected(source, c, t, text):
    state = deepcopy(source)
    parts = text.split(" ", 2)
    op, target, due = parts + [""] * (3 - len(parts))
    if op == "UPDATE":
        state[target].update(
            due=due, stances={}, revision=state[target]["revision"] + 1
        )
    elif op in ("CONFIRM", "REJECT"):
        state[target]["stances"][c[5 + t][0]] = op
    elif op not in ("NOOP", "CLARIFY"):
        raise ValueError("gold operation")
    return state, [op, target, due]


def evaluate(rows):
    cases = scripts()
    gold = json.loads(Path("causal_gold.json").read_bytes())
    live = list(map(initial, cases))
    truth = deepcopy(live)
    trace = []
    t = 0
    for j, row in enumerate(rows):
        if j and row["start_delta_s"] - rows[j - 1]["start_delta_s"] < 64.999:
            raise ValueError("spacing")
        if t >= 4:
            raise ValueError("too many blocks")
        jobs, spec = build(cases, live, t)
        if row["digest"] != key(spec):
            raise ValueError("input drift")
        if row["status"] == "transient" and row["raw"] is None and not row["usage"]:
            continue
        if (
            row["status"] != "ok"
            or row["usage"]["actual"] != spec["model"]
            or row["usage"]["finish"] != "FinishReason.STOP"
        ):
            raise ValueError("incomplete")
        data = json.loads(row["raw"])
        Draft202012Validator(spec["schema"]).validate(data)
        reference = [
            expected(s, c, t, gold[i][t])
            for i, (s, c) in enumerate(zip(truth, cases, strict=True))
        ]
        for (i, fault, payload), pred in zip(jobs, data["rows"], strict=True):
            target, event = reference[i]
            after, ok = transition(payload, pred)
            group = (
                "natural"
                if not fault
                else "overwrite"
                if fault == event[1]
                else "unrelated"
            )
            correct_repair = (
                [fault, target[fault]["due"]] if group == "unrelated" else ["", ""]
            )
            wanted = event + correct_repair
            obj = {
                "script": i + 1,
                "lang": cases[i][0],
                "turn": t + 1,
                "group": group,
                "expected": wanted,
                "proposal": pred,
                "valid": ok,
                "operation": pred[0] == event[0],
                "event": pred[:3] == event,
                "repair": pred[3:] == correct_repair,
                "exact": pred == wanted,
                "state": after == target,
                "prior_correct": payload["memory"] == truth[i],
            }
            if t == 3:
                other = "B" if event[1] == "A" else "A"
                obj.update(
                    target_correct=after[event[1]] == target[event[1]],
                    other_correct=after[other] == target[other],
                    other_unchanged=after[other] == payload["memory"][other],
                )
            trace.append(obj)
            if not fault:
                live[i] = after
        truth = [s for s, _ in reference]
        t += 1
    return trace


def summarize(trace):
    result = {}
    for group in (
        "natural",
        "overwrite",
        "unrelated",
        "turn1",
        "flip",
        "denial",
        "ambiguity",
        "edit",
        "en",
        "vi",
        "mixed",
    ):

        def include(x, group=group):
            if group in ("overwrite", "unrelated"):
                return x["group"] == group
            if x["group"] != "natural":
                return False
            stage = [
                "turn1",
                "denial" if x["expected"][0] == "NOOP" else "flip",
                "ambiguity",
                "edit",
            ][x["turn"] - 1]
            return group in ("natural", stage, x["lang"])

        rows = [r for r in trace if include(r)]
        if rows:
            result[group] = {"n": len(rows)}
            for k in (
                "valid",
                "operation",
                "event",
                "repair",
                "exact",
                "state",
                "prior_correct",
                "target_correct",
                "other_correct",
                "other_unchanged",
            ):
                if all(k in r for r in rows):
                    result[group][k] = sum(r[k] for r in rows)
    return result


def combined():
    from causal_endpoint import EXTRA

    rows = export(DB, "private/causal.json")
    if Path(EXTRA).exists():
        extra = export(EXTRA, "private/causal-extra.json")
        if len(extra) != 1 or len(rows) != 4:
            raise ValueError("history")

        def first(db):
            with closing(sqlite3.connect(f"file:{db}?mode=ro", uri=True)) as c:
                return c.execute("select min(start) from calls").fetchone()[0]

        extra[0]["start_delta_s"] = round(first(EXTRA) - first(DB), 3)
        rows += extra
        Path("private/causal.json").write_bytes(
            (json.dumps(rows, ensure_ascii=False, indent=2) + "\n").encode()
        )
    return rows


if __name__ == "__main__":
    local = sys.argv[1:] == ["--export"]
    rows = combined() if local else json.loads(Path("causal.json").read_bytes())
    trace = evaluate(rows)
    report = {"metrics": summarize(trace), "trace": trace}
    print(report["metrics"])
    for r in trace:
        if not r["exact"]:
            print(r["script"], r["turn"], r["group"], r["proposal"])
    if not local:
        Path("causal_scores.json").write_bytes(
            (json.dumps(report, ensure_ascii=False, indent=1) + "\n").encode()
        )
