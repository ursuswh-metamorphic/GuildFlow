"""Offline, allowlisted L1 report. Never export generated prose or call the provider."""

import json
import os
import re
from pathlib import Path

from app.core.private_files import private_directory, private_file
from app.intelligence.graph import digest
from app.intelligence.provider import PROMPT_VERSION
from scripts.remaining_evaluation import Ledger
from scripts.research_free import ENDPOINT, MODEL, contexts
from scripts.research_v4 import FROZEN, fixtures, normalize

TASKS = ("extract", "ground", "when", "how", "atomize", "verifyAtoms")
ERRORS = {
    "PROVIDER_HTTP_ERROR",
    "INVALID_OR_UNAVAILABLE_PROVIDER",
    "INCOMPLETE_PROVIDER_OUTPUT",
    "CONTEXT_LIMIT",
    "INVALID_SIGNED_QUOTE",
    "INVALID_REQUEST_QUOTE",
    "INCOMPLETE_ATOMS",
    "MISSING_USAGE",
    "UNEXPECTED_FAILURE",
    "PROVIDER_RESPONSE_LIMIT",
    "CREDENTIAL_ECHO_BLOCKED",
}
SCOPE = {"CONFLICTING", "IN_SCOPE", "OUT_OF_SCOPE", "AMBIGUOUS", "INSUFFICIENT_INFORMATION"}
GROUND = {"SUPPORTED", "CONTRADICTED", "AMBIGUOUS", "INSUFFICIENT"}


def allowed(value, domain):
    if value not in domain:
        raise ValueError("UNKNOWN_VALUE")
    return value


def count(value):
    if type(value) is not int or value < 0:
        raise ValueError("INVALID_COUNTER")
    return value


def decisions(output, arm, context):
    signed, request = (s["text"] for s in context["sources"])
    expected = next(row[4] for row in fixtures()["scope"] if row[1] == context["focusIssueId"])
    unmatched = {normalize(phrase): (i, label) for i, (phrase, label) in enumerate(expected, 1)}
    result = {"expected": len(expected), "items": []}
    if arm == "product":
        analysis = output["analysis"]
        items = analysis["requirements"]
        by_id = {r["requirementId"]: r["status"] for r in output["grounding"]["assessments"]}
        result["groupScope"] = allowed(analysis["scope"]["label"], SCOPE)
        result["groupSignedCitationCount"] = len(analysis["scope"]["agreementCitations"])
        result["reviewRequired"] = output["humanReviewRequired"] is True
        result["acceptedCount"] = len(output["acceptedObligations"])
    else:
        items = output["atoms"]
        by_id = {r["atomId"]: r for r in output["assessments"]}
    for item in items:
        idx, label = unmatched.pop(normalize(item["statement"]), (None, None))
        # Post-hoc inventory only. A mention (including negation) earns no credit.
        row = {
            "literalMatchIndex": idx,
            "mentions": [
                word
                for word in ("csv", "pdf", "invoice", "reminder")
                if re.search(rf"\b{word}s?\b", item["statement"], re.I)
            ],
        }
        if arm == "product":
            row["grounding"] = allowed(by_id[item["id"]], GROUND)
            row["signedCitation"] = any(
                c["sourceId"] == context["sources"][0]["id"] and c["quote"] in signed
                for c in item["citations"]
            )
            row["discussionCitation"] = any(
                c["sourceId"] == context["sources"][1]["id"] and c["quote"] in request
                for c in item["citations"]
            )
        else:
            check = by_id[item["atomId"]]
            row["grounding"] = allowed(check["requestGrounding"], GROUND)
            row["scope"] = allowed(check["scope"], SCOPE)
            row["scopeMatch"] = row["scope"] == label if idx else None
            row["requestSpan"] = span(request, item["quote"])
            row["signedSpan"] = span(signed, check["signedQuote"])
        result["items"].append(row)
    result["literalMatches"] = len(expected) - len(unmatched)
    return result


def span(text, quote):
    if not quote:
        return None
    start = text.index(quote)
    return [start, start + len(quote)]


def summarize(path):
    if not path.is_file():
        raise ValueError("MISSING_LEDGER")
    header = json.loads(path.read_text(encoding="utf8").splitlines()[0])["value"]
    expected = dict(
        dataset=FROZEN, model=MODEL, endpoint=ENDPOINT, prompt=PROMPT_VERSION, maximum=12, paidUSD=0
    )
    if any(header.get(k) != v for k, v in expected.items()):
        raise ValueError("WRONG_LEDGER")
    ledger = Ledger(path, header, resume=True)
    rows = iter(ledger.values()[1:])
    results = []
    sent = tokens = 0
    failed = False
    for ctx in contexts():
        for arm, limit in [("product", 4), ("atomic", 2)]:
            if failed:
                break
            n = 0
            while True:
                r = next(rows, None)
                if not r or (r["case"], r["arm"], r["inputHash"]) != (
                    ctx["focusIssueId"],
                    arm,
                    digest(ctx),
                ):
                    raise ValueError("INCOMPLETE_OR_WRONG_RUN")
                if r["kind"] == "RESULT":
                    break
                sent += 1
                n += 1
                if r["kind"] != "RESERVED" or r["number"] != sent or n > limit:
                    raise ValueError("INVALID_RESERVATION")
            trace = r["trace"]
            if n != count(trace["requests"]):
                raise ValueError("UNACCOUNTED_REQUEST")
            row = dict(
                case=ctx["focusIssueId"],
                arm=arm,
                inputHash=digest(ctx),
                elapsedMs=count(r["ms"]),
                usageComplete=trace["usageComplete"] is True,
                requestBytes={
                    allowed(k, TASKS): count(v)
                    for k, v in trace.get("requestBytesByStage", {}).items()
                },
                **{
                    k: count(trace[k])
                    for k in ("requests", "inputTokens", "outputTokens", "latencyMs", "pacingMs")
                },
            )
            tokens += row["inputTokens"] + row["outputTokens"]
            failed = r["error"] is not None
            if failed:
                row["failure"] = r["error"] if r["error"] in ERRORS else "OTHER"
                if "lastHttpStatus" in trace:
                    row["httpStatus"] = count(trace["lastHttpStatus"])
            else:
                row["decisions"] = decisions(r["output"], arm, ctx)
            results.append(row)
    if next(rows, None) is not None:
        raise ValueError("UNEXPECTED_CONTINUATION")
    return dict(
        **expected,
        requests=sent,
        reportedTokens=tokens,
        stoppedOnFailure=failed,
        ledgerHead=ledger.rows[-1]["hash"],
        results=results,
    )


if __name__ == "__main__":
    base = private_directory(Path(os.environ["LOCALAPPDATA"]) / "GuildFlow" / "ai", operator=True)
    print(json.dumps(summarize(private_file(base / "gf4-export-billing-20261217.jsonl")), indent=2))
