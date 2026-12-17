"""Read-only scoring of the finite RI-1 panel, never sends data."""

import json
from collections import Counter

from app.intelligence.graph import digest
from scripts.ri.dataset import ROOT, eligible, load, save
from scripts.ri.inventory import inventory
from scripts.ri.live import (
    Direct,
    Selection,
    Unit,
    Verdict,
    bind,
    identity,
    inputs,
    sparse,
    validate,
)
from scripts.ri.scoring import norm, score


def verify(data):
    rows = data["records"]
    if rows[0] != identity() or rows[-1]["kind"] not in {"COMPLETE", "STOP"}:
        raise ValueError("Incomplete study")
    previous = "0" * 64
    for n, value in enumerate(rows, 1):
        previous = digest(dict(previous=previous, sequence=n, value=value))
    if previous != data["head"]:
        raise ValueError("Journal drift")
    reservations = [x for x in rows if x.get("kind") == "RESERVE"]
    traces = [x for x in rows if x.get("kind") == "TRACE"]
    if [x["n"] for x in reservations] != list(range(1, len(traces) + 1)) or len(traces) > 12:
        raise ValueError("Budget or reservation mismatch")
    if [x["task"] for x in reservations] != [x["task"] for x in traces]:
        raise ValueError("Stage mismatch")
    if rows[-1]["kind"] == "COMPLETE" and any(
        t["http"] != 200 or not t["usageComplete"] or t["requests"] != 1 for t in traces
    ):
        raise ValueError("Usage mismatch")
    return traces, {r["stage"]: r["output"] for r in rows if r.get("kind") == "STAGE"}


def analyze(data):
    traces, outputs = verify(data)
    totals = {
        k: sum(t[k] for t in traces)
        for k in ("requests", "inputTokens", "outputTokens", "latencyMs", "pacingMs")
    }
    cases = inputs()
    labels = load()[1]
    result = dict(usage=totals, status=data["records"][-1], methods={})

    def evaluate(task, items, needed):
        by_case = {k: [x for x in items if x["case"] == k] for k in cases}
        scores = score(by_case, labels, cases)
        evidence = Counter()
        for k, rows in by_case.items():
            expected = {norm(a["text"]): a["evidence"] for a in labels[k]["atoms"]}
            for item in rows:
                if "clauses" in item:
                    gold = expected.pop(norm(item["text"]), None)
                    evidence["citations"] += len(item["clauses"])
                    if gold is not None:
                        evidence["matchedRefs"] += len(item["clauses"])
                        evidence["relevant"] += len(set(item["clauses"]) & gold.keys())
                        evidence["exactSet"] += set(item["clauses"]) == set(gold)
        costs = {k: sum(t[k] for t in traces if t["task"] in needed) for k in totals}
        result["methods"][task] = dict(metrics=scores, cost=costs, evidence=evidence)

    for task in ("directRI", "extractRI", "inventoryRI"):
        if task not in outputs:
            continue
        model = Direct if task == "directRI" else Unit
        generated = bind([model.model_validate(r, extra="ignore") for r in outputs[task]], cases)
        if generated != outputs[task]:
            raise ValueError("Source reconstruction")
        evaluate(task, generated, [task])
    if "inventoryRI" not in outputs:
        return result
    original = outputs["extractRI"]

    def units(rows, k):
        return Counter(norm(x["text"]) for x in rows if x["case"] == k)

    result["agreement"] = {
        k: dict(
            secondModel=units(original, k) == units(outputs["inventoryRI"], k),
            structural=units(original, k) == Counter(norm(x["text"]) for x in inventory(c)),
            exact=units(original, k) == Counter(norm(x["text"]) for x in labels[k]["atoms"]),
        )
        for k, c in cases.items()
    }
    selected = {}
    for task in ["fullRI", "sparseRI", "identifyRI", "inferRI", "recheckRI"]:
        if task not in outputs:
            continue
        by_id = {}
        for x in original:
            signed = eligible(cases[x["case"]])
            if task == "sparseRI":
                signed = sparse(x["text"], signed)
            if task == "inferRI":
                signed = {k: signed[k] for k in selected[x["id"]]}
            by_id[x["id"]] = dict(signed=signed)
        schema = Selection if task == "identifyRI" else Verdict
        verdicts = validate([schema.model_validate(v) for v in outputs[task]], by_id)
        if task == "identifyRI":
            selected = {v["id"]: v["clauses"] for v in verdicts}
            continue
        lookup = {v["id"]: v for v in verdicts}
        evaluate(
            task,
            [{**x, **lookup[x["id"]]} for x in original],
            ["extractRI", task] + (["identifyRI"] if task == "inferRI" else []),
        )
    return result


if __name__ == "__main__":
    result = analyze(json.loads((ROOT / "runs/live.json").read_bytes()))
    save("runs/live-score.json", result)
    print(result["status"], result["usage"], result.get("agreement"))
    for k, r in result["methods"].items():
        s = r["metrics"]
        print(
            k,
            s["matched"],
            s["predicted"],
            s.get("joint"),
            s.get("macro"),
            r["evidence"],
            r["cost"],
        )
