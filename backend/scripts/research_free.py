"""Single-use, explicitly authorized standalone synthetic study."""

import argparse
import hashlib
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
from app.intelligence.provider import PROMPT_VERSION, TASKS, ProviderUnavailable, StructuredProvider
from app.intelligence.service import run_analysis
from scripts.evaluate_intelligence import synthetic_context
from scripts.remaining_evaluation import Ledger
from scripts.research_v4 import FROZEN, fixtures

MODEL = "openai/gpt-oss-120b"
ENDPOINT = "https://api.groq.com/openai/v1"
PROMPTS = {
    "atomize": "Return each independently requested action exactly once as a short verb phrase. "
    "Use only the DISCUSSION. Copy a verbatim substring as quote for each. "
    "Split independent actions even in one sentence. Do not infer additional requirements.",
    "verifyAtoms": "Evaluate each supplied atom separately. For requestGrounding use only the "
    "discussion. For scope use only SIGNED clauses. IN_SCOPE requires positive coverage. "
    "CONFLICTING violates an explicit prohibition. OUT_OF_SCOPE means explicitly excluded work. "
    "AMBIGUOUS means unclear request. Otherwise INSUFFICIENT_INFORMATION. "
    "Copy the shortest exact signed clause as signedQuote, or empty for insufficient information. "
    "Never infer acceptance. Return one assessment per atomId.",
}


class Atom(Input):
    statement: str = Field(min_length=1, max_length=160)
    quote: str = Field(min_length=1, max_length=200)


class Split(Input):
    atoms: list[Atom] = Field(min_length=1, max_length=8)


class Assessment(Input):
    atomId: str = Field(pattern=r"^R[1-8]$")
    requestGrounding: Literal["SUPPORTED", "CONTRADICTED", "INSUFFICIENT", "AMBIGUOUS"]
    scope: Literal[
        "IN_SCOPE", "CONFLICTING", "OUT_OF_SCOPE", "INSUFFICIENT_INFORMATION", "AMBIGUOUS"
    ]
    signedQuote: str = Field(max_length=200)


class Batch(Input):
    assessments: list[Assessment] = Field(min_length=1, max_length=8)


def contexts():
    return [
        synthetic_context(dict(id=name, request=text, signedScope=scope))
        for part, name, scope, text, _ in fixtures()["scope"]
        if part == "dev" and name in {"export", "billing"}
    ]


def independent(context, provider):
    signed, discussion = context["sources"]
    split = provider.complete("atomize", {"context": {"sources": [discussion]}}, Split)
    atoms = []
    for i, atom in enumerate(split.atoms, 1):
        if not atom.quote.strip() or atom.quote not in discussion["text"]:
            raise PolicyViolation("INVALID_REQUEST_QUOTE")
        atoms.append({"atomId": f"R{i}", **atom.model_dump()})
    result = provider.complete(
        "verifyAtoms", {"context": {"sources": [signed, discussion]}, "atoms": atoms}, Batch
    )
    ids = [a.atomId for a in result.assessments]
    if len(ids) != len(atoms) or set(ids) != {a["atomId"] for a in atoms}:
        raise PolicyViolation("INCOMPLETE_ATOMS")
    for row in result.assessments:
        if row.signedQuote not in signed["text"] or (
            not row.signedQuote.strip() and row.scope != "INSUFFICIENT_INFORMATION"
        ):
            raise PolicyViolation("INVALID_SIGNED_QUOTE")
    return {"atoms": atoms, **result.model_dump()}


def study(settings, ledger, transport=None):
    if (settings.ai_model, settings.ai_endpoint) != (
        MODEL,
        ENDPOINT,
    ) or PROMPT_VERSION != "guildflow-intelligence-17":
        raise ValueError("STUDY_CONFIGURATION_CHANGED")
    if len(ledger.rows) != 1:
        raise ValueError("NO_RESUME")
    sent = 0
    total = 0
    # Separate CLI only. The service never registers these experimental task names.
    with patch.dict(TASKS, PROMPTS):
        for context in contexts():
            for name, limit in [("product", 4), ("atomic", 2)]:
                provider = StructuredProvider(
                    settings, transport=transport, max_requests=limit, capture_outputs=True
                )
                marker = {
                    "case": context["focusIssueId"],
                    "arm": name,
                    "inputHash": digest(context),
                }

                def reserve(marker=marker, previous=total):
                    nonlocal sent
                    if sent >= 12 or previous >= 86400:
                        raise PolicyViolation("AUTHORIZED_LIMIT")
                    sent += 1
                    ledger.append(dict(kind="RESERVED", **marker, number=sent))
                    print("Reserved", sent, marker["case"], marker["arm"], flush=True)

                provider.before_request = reserve
                started = time.monotonic()
                result = None
                error = None
                try:
                    result = (
                        run_analysis(context, provider)
                        if name == "product"
                        else independent(context, provider)
                    )
                except (ProviderUnavailable, PolicyViolation) as exc:
                    error = str(exc)
                except Exception:
                    error = "UNEXPECTED_FAILURE"
                trace = provider.trace
                total += trace["inputTokens"] + trace["outputTokens"]
                if not trace["usageComplete"] and error is None:
                    error = "MISSING_USAGE"
                ledger.append(
                    dict(
                        kind="RESULT",
                        **marker,
                        output=result,
                        error=error,
                        trace=trace,
                        stages=provider.captured_outputs,
                        ms=round((time.monotonic() - started) * 1000),
                    )
                )
                print(
                    name, "stopped" if error else "complete", trace["requests"], total, flush=True
                )
                if error:
                    return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved-free-export-billing", action="store_true")
    args = parser.parse_args()
    if not args.approved_free_export_billing:
        parser.error("Single batch authorization required")
    base = private_directory(Path(os.environ["LOCALAPPDATA"]) / "GuildFlow" / "ai", operator=True)
    config = base / "groq.env"
    private_file(config)
    settings = Settings(_env_file=config)
    if not settings.ai_enabled or not settings.ai_api_key:
        raise ValueError("FREE_CONFIGURATION_REQUIRED")
    settings = settings.model_copy(
        update=dict(
            ai_request_interval_seconds=65,
            ai_max_output_tokens=1600,
            ai_max_input_tokens=24000,
            ai_max_request_bytes=24576,
            ai_estimated_request_token_budget=7200,
        )
    )
    ledger = Ledger(
        base / "gf4-export-billing-20261217.jsonl",
        dict(
            dataset=FROZEN,
            model=MODEL,
            endpoint=ENDPOINT,
            prompt=PROMPT_VERSION,
            paidUSD=0,
            maximum=12,
            harnessHash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        ),
    )
    if not study(settings, ledger):
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        raise SystemExit("Stopped: " + type(exc).__name__) from None
