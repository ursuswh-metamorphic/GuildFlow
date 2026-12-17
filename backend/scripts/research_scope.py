"""L3. One bounded, synthetic-only comparison. No application registration."""

import argparse
import hashlib
import json
import os
import time
from pathlib import Path
from typing import Literal
from unittest.mock import patch

from pydantic import Field

from app.api.schemas import Input
from app.core.config import Settings
from app.core.private_files import private_directory, private_file
from app.intelligence.graph import digest
from app.intelligence.policy import PolicyViolation
from app.intelligence.provider import PROMPT_VERSION, TASKS, StructuredProvider
from scripts.remaining_evaluation import Ledger
from scripts.research_free import ENDPOINT, MODEL

DATA = Path(__file__).resolve().parents[2] / "docs/research/scope-l3.json"
FREEZE = "719caa258dcc1d0968efd1249bed4d8fe35789f47acfe7321c8126ec974fe13a"
LOG = "gf-l3-six-synthetic-20261217.jsonl"
ORDER = (("ABC", "plain"), ("ABC", "audit"), ("DEF", "audit"), ("DEF", "plain"))
SPLIT = (
    "Treat each case independently. Extract all requested actions from its discussion. "
    "Each item must use one or more verbatim substrings (parts) from that case in reading "
    "order. Joining parts with spaces must produce the full action, no paraphrasing. "
    "Return one item per independent requirement. Preserve conditions and negations."
)
PROMPTS = {
    "plain": SPLIT,
    "audit": SPLIT + " Before returning, check every coordinated phrase. Split independently "
    "deliverable actions even when expressed in one sentence. For distinct deliverables sharing "
    "a verb, reuse the exact verb from the sentence in each item. Keep a single bundled object "
    "or jointly necessary conditions of one action together. Check both omissions and duplicates.",
    "judgeScope": "Each case is independent. For each supplied atomId, judge the request against "
    "its discussion, then scope solely against that case's signed clauses. Check for missing "
    "actions or merged independent actions. Mark such a case in reviewCases. For a merged atom "
    "use AMBIGUOUS. IN_SCOPE needs affirmative coverage. CONFLICTING means violation of a ban. "
    "OUT_OF_SCOPE requires explicit exclusion. AMBIGUOUS means unclear meaning or conflicting "
    "clauses. Otherwise use INSUFFICIENT_INFORMATION. Cite the IDs of all relevant signed "
    "clauses, including limitations. Use [] when none apply. Never infer acceptance. "
    "Return exactly one decision per supplied atomId. Never cite another case.",
}


class Fragment(Input):
    caseId: Literal["A", "B", "C", "D", "E", "F"]
    parts: list[str] = Field(min_length=1, max_length=4)


class Segmentation(Input):
    actions: list[Fragment] = Field(min_length=1, max_length=12)


class Verdict(Input):
    atomId: str = Field(pattern=r"^[A-F][1-4]$")
    grounding: Literal["SUPPORTED", "INSUFFICIENT", "AMBIGUOUS", "CONTRADICTED"]
    scope: Literal[
        "IN_SCOPE", "OUT_OF_SCOPE", "CONFLICTING", "AMBIGUOUS", "INSUFFICIENT_INFORMATION"
    ]
    clauseIds: list[str] = Field(max_length=2)


class Verification(Input):
    decisions: list[Verdict] = Field(min_length=1, max_length=12)
    reviewCases: list[str] = Field(max_length=3)


def cases():
    raw = DATA.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != FREEZE:
        raise ValueError("Study inputs changed")
    return json.loads(raw)["cases"]


def sources(panel):
    return {
        k: dict(
            caseId=k,
            discussion=text,
            signed={f"{k}-S{i}": value for i, value in enumerate(clauses, 1)},
        )
        for k, _, text, clauses, _ in cases()
        if k in panel
    }


def bind(inputs, split):
    """Only unambiguous, ordered whole-word slices of the same case may leave this step."""
    atoms = []
    seen = set()
    counts = dict.fromkeys(inputs, 0)
    for item in split.actions:
        k = item.caseId
        if k not in inputs or counts[k] >= 4:
            raise PolicyViolation("INVALID_CASE")
        text = inputs[k]["discussion"]
        spans = []
        for fragment in item.parts:
            part = fragment.strip().rstrip(".").strip()
            start = text.find(part)
            end = start + len(part)
            if (
                not part
                or start < 0
                or text.count(part) != 1
                or start
                and text[start - 1].isalnum()
                or end < len(text)
                and text[end].isalnum()
                or spans
                and start < spans[-1][1]
            ):
                raise PolicyViolation("INVALID_REQUEST_SPAN")
            spans.append([start, end])
        claim = " ".join(text[a:b] for a, b in spans)
        if (k, claim.casefold()) in seen:
            raise PolicyViolation("DUPLICATE_ACTION")
        seen.add((k, claim.casefold()))
        counts[k] += 1
        atoms.append(dict(caseId=k, atomId=f"{k}{counts[k]}", spans=spans))
    if not all(counts.values()):
        raise PolicyViolation("MISSING_CASE")
    return atoms


def sentence(text, atom):
    return " ".join(text[a:b] for a, b in atom["spans"])


def verify(inputs, atoms, judgement):
    ids = [v.atomId for v in judgement.decisions]
    if len(ids) != len(atoms) or set(ids) != {a["atomId"] for a in atoms}:
        raise PolicyViolation("INCOMPLETE_OR_DUPLICATE")
    if not set(judgement.reviewCases) <= inputs.keys() or len(set(judgement.reviewCases)) != len(
        judgement.reviewCases
    ):
        raise PolicyViolation("INVALID_REVIEW")
    for v in judgement.decisions:
        allowed = inputs[v.atomId[0]]["signed"]
        if len(set(v.clauseIds)) != len(v.clauseIds) or not set(v.clauseIds) <= allowed.keys():
            raise PolicyViolation("INVALID_CLAUSE")
        if not v.clauseIds and v.scope not in {"INSUFFICIENT_INFORMATION", "AMBIGUOUS"}:
            raise PolicyViolation("MISSING_CLAUSE")
    return judgement.model_dump()


def compare(inputs, arm, call):
    discussions = [dict(caseId=k, discussion=s["discussion"]) for k, s in inputs.items()]
    atoms = bind(inputs, call(arm, {"cases": discussions}, Segmentation))
    candidates = [
        dict(
            atomId=a["atomId"],
            caseId=a["caseId"],
            action=sentence(inputs[a["caseId"]]["discussion"], a),
        )
        for a in atoms
    ]
    out = call("judgeScope", dict(cases=list(inputs.values()), atoms=candidates), Verification)
    return dict(atoms=atoms, **verify(inputs, atoms, out))


def identity():
    return dict(
        dataset=FREEZE,
        model=MODEL,
        endpoint=ENDPOINT,
        prompt=PROMPT_VERSION,
        promptsHash=digest(PROMPTS),
        maximum=8,
        paidLimitUSD=0,
    )


def run(settings, ledger, transport=None):
    if (
        not settings.ai_enabled
        or settings.ai_model != MODEL
        or settings.ai_endpoint != ENDPOINT
        or PROMPT_VERSION != "guildflow-intelligence-17"
        or ledger.values() != [identity()]
    ):
        raise ValueError("Unapproved configuration or existing run")
    sent = tokens = 0
    with patch.dict(TASKS, PROMPTS):
        for panel, arm in ORDER:
            provider = StructuredProvider(settings, transport=transport, max_requests=2)
            marker = dict(panel=panel, arm=arm)

            def call(task, data, output, provider=provider, marker=marker, prior=tokens):
                nonlocal sent

                def reserve():
                    nonlocal sent
                    if (
                        sent >= 8
                        or prior + provider.trace["inputTokens"] + provider.trace["outputTokens"]
                        >= 57600
                    ):
                        raise PolicyViolation("LIMIT")
                    sent += 1
                    ledger.append(
                        dict(
                            kind="RESERVED",
                            number=sent,
                            task=task,
                            inputHash=digest(data),
                            **marker,
                        )
                    )
                    print("Reserved", sent, task, marker["panel"], flush=True)

                provider.before_request = reserve
                value = provider.complete(task, data, output)
                if not provider.trace["usageComplete"]:
                    raise PolicyViolation("USAGE_UNAVAILABLE")
                return value

            started = time.monotonic()
            result = None
            failure = None
            try:
                result = compare(sources(panel), arm, call)
            except Exception as exc:
                failure = type(exc).__name__
                if str(exc) in {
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
                }:
                    failure = str(exc)
            trace = provider.trace
            tokens += trace["inputTokens"] + trace["outputTokens"]
            ledger.append(
                dict(
                    kind="RESULT",
                    **marker,
                    output=result,
                    failure=failure,
                    trace=trace,
                    elapsedMs=round((time.monotonic() - started) * 1000),
                )
            )
            print(panel, arm, failure or "complete", sent, tokens, flush=True)
            if failure:
                return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved-l3-free", action="store_true")
    if not parser.parse_args().approved_l3_free:
        parser.error("Single-use owner approval required")
    cases()
    base = private_directory(Path(os.environ["LOCALAPPDATA"]) / "GuildFlow" / "ai", operator=True)
    settings = Settings(_env_file=private_file(base / "groq.env"))
    if not settings.ai_api_key or settings.ai_model != MODEL or settings.ai_endpoint != ENDPOINT:
        raise ValueError("Unexpected configuration")
    settings = settings.model_copy(
        update=dict(
            ai_request_interval_seconds=65,
            ai_max_output_tokens=1800,
            ai_max_input_tokens=24000,
            ai_max_request_bytes=24576,
            ai_estimated_request_token_budget=7200,
            ai_reasoning_effort="low",
        )
    )
    if not run(settings, Ledger(base / LOG, identity())):
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        raise SystemExit("Stopped: " + type(exc).__name__) from None
