"""Offline L3 scoring from a completed private ledger, with no free text export."""

import json
import os
from collections import Counter
from pathlib import Path

from app.core.private_files import private_directory, private_file
from app.intelligence.graph import digest
from scripts.remaining_evaluation import Ledger
from scripts.research_scope import (
    LOG,
    ORDER,
    Fragment,
    Segmentation,
    Verification,
    bind,
    cases,
    identity,
    sentence,
    sources,
    verify,
)
from scripts.research_v4 import normalize


def validate(inputs, output):
    """Revalidate the public coordinates and derive candidate inputs from frozen text."""
    parts = []
    for atom in output["atoms"]:
        k = atom["caseId"]
        text = inputs[k]["discussion"]
        parts.append(Fragment(caseId=k, parts=[text[a:b] for a, b in atom["spans"]]))
    atoms = bind(inputs, Segmentation(actions=parts))
    if atoms != output["atoms"]:
        raise ValueError("Altered coordinates")
    verdict = Verification(decisions=output["decisions"], reviewCases=output["reviewCases"])
    return dict(atoms=atoms, **verify(inputs, atoms, verdict))


def score(records):
    expected = {k: pairs for k, _, _, _, pairs in cases()}
    metrics = Counter()
    confusion = Counter()
    for r in records:
        inputs = sources(r["panel"])
        out = validate(inputs, r["output"])
        verdicts = {v["atomId"]: v for v in out["decisions"]}
        for k, case in inputs.items():
            refs = {
                normalize(t): (label, {f"{k}-S{i}" for i in indexes})
                for t, label, indexes in expected[k]
            }
            metrics["expected"] += len(refs)
            metrics["reviewCases"] += k in out["reviewCases"]
            for atom in out["atoms"]:
                if atom["caseId"] != k:
                    continue
                metrics["predicted"] += 1
                v = verdicts[atom["atomId"]]
                label, clauses = refs.pop(
                    normalize(sentence(case["discussion"], atom)), ("EXTRA", None)
                )
                confusion[(label, v["scope"])] += 1
                grounded = v["grounding"] == "SUPPORTED"
                exact = set(v["clauseIds"]) == clauses
                match = label == v["scope"]
                metrics["matched"] += label != "EXTRA"
                metrics["scopeMatched"] += match
                metrics["grounded"] += grounded
                metrics["clauseSetMatched"] += exact
                metrics["joint"] += match and grounded and exact and k not in out["reviewCases"]
                if grounded and v["scope"] == "IN_SCOPE" and k not in out["reviewCases"]:
                    metrics["unsupportedPositive"] += not (match and exact)
            for label, _ in refs.values():
                confusion[(label, "MISSING")] += 1
    p, t, m = metrics["predicted"], metrics["expected"], metrics["matched"]
    labels = sorted({k[0] for k in confusion} - {"EXTRA"})
    per_class = {}
    for label in labels:
        tp = confusion[label, label]
        predicted = sum(n for (_, b), n in confusion.items() if b == label)
        gold = sum(n for (a, _), n in confusion.items() if a == label)
        per_class[label] = dict(
            precision=tp / predicted if predicted else 0,
            recall=tp / gold,
            f1=2 * tp / (predicted + gold),
        )
    return dict(
        **metrics,
        precision=m / p,
        recall=m / t,
        f1=2 * m / (p + t),
        confusion={f"{a}/{b}": n for (a, b), n in sorted(confusion.items())},
        perClass=per_class,
        scopeMacroF1=sum(x["f1"] for x in per_class.values()) / len(labels),
    )


def count(value):
    if type(value) is not int or value < 0:
        raise ValueError("Invalid counter")
    return value


def report(path):
    if not path.is_file():
        raise ValueError("Missing study")
    ledger = Ledger(path, identity(), resume=True)
    rows = iter(ledger.values()[1:])
    records = []
    total = tokens = 0
    failed = False
    for panel, arm in ORDER:
        inputs = sources(panel)
        r = next(rows, None)
        reserved = []
        for task in [arm, "judgeScope"]:
            if not r or r.get("kind") != "RESERVED":
                break
            total += 1
            if (r["number"], r["task"], r["panel"], r["arm"]) != (total, task, panel, arm):
                raise ValueError("Reservation mismatch")
            reserved.append(r["inputHash"])
            r = next(rows, None)
        if not r or (r["kind"], r["panel"], r["arm"]) != ("RESULT", panel, arm):
            raise ValueError("Incomplete ledger")
        trace = r["trace"]
        if count(trace["requests"]) != len(reserved):
            raise ValueError("Usage mismatch")
        summary = dict(
            panel=panel,
            arm=arm,
            elapsedMs=count(r["elapsedMs"]),
            **{
                k: count(trace[k])
                for k in ("requests", "inputTokens", "outputTokens", "latencyMs", "pacingMs")
            },
            http=[
                count(trace["httpByStage"][task]["httpStatus"])
                for task in (arm, "judgeScope")
                if task in trace.get("httpByStage", {})
            ],
            usageComplete=trace["usageComplete"] is True,
        )
        records.append(summary)
        tokens += summary["inputTokens"] + summary["outputTokens"]
        if r["failure"] is not None:
            failed = True
            summary["failure"] = (
                r["failure"]
                if r["failure"]
                in {
                    "INVALID_CLAUSE",
                    "INVALID_REQUEST_SPAN",
                    "MISSING_CLAUSE",
                    "MISSING_CASE",
                    "INVALID_CASE",
                    "INVALID_REVIEW",
                    "DUPLICATE_ACTION",
                    "INCOMPLETE_OR_DUPLICATE",
                    "PROVIDER_HTTP_ERROR",
                    "USAGE_UNAVAILABLE",
                    "INCOMPLETE_PROVIDER_OUTPUT",
                    "CONTEXT_LIMIT",
                    "INVALID_OR_UNAVAILABLE_PROVIDER",
                }
                else "OTHER"
            )
            break
        output = validate(inputs, r["output"])
        discussions = [dict(caseId=k, discussion=x["discussion"]) for k, x in inputs.items()]
        candidates = [
            dict(
                atomId=a["atomId"],
                caseId=a["caseId"],
                action=sentence(inputs[a["caseId"]]["discussion"], a),
            )
            for a in output["atoms"]
        ]
        if reserved != [
            digest(dict(cases=discussions)),
            digest(dict(cases=list(inputs.values()), atoms=candidates)),
        ]:
            raise ValueError("Input changed")
        if not summary["usageComplete"] or summary["http"] != [200, 200]:
            raise ValueError("Unverified request")
        summary["output"] = output
    if next(rows, None) is not None:
        raise ValueError("Ledger has extra records")
    return dict(
        **identity(),
        ledgerHead=ledger.rows[-1]["hash"],
        requests=total,
        tokens=tokens,
        records=records,
        stopped=failed,
        metrics={}
        if failed
        else {arm: score([r for r in records if r["arm"] == arm]) for arm in ("plain", "audit")},
    )


if __name__ == "__main__":
    base = private_directory(Path(os.environ["LOCALAPPDATA"]) / "GuildFlow" / "ai", operator=True)
    print(json.dumps(report(private_file(base / LOG)), indent=2))
