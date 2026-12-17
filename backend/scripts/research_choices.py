"""L4. Closed segmentation choices for the three previously unsent synthetic cases."""

import argparse
import json
import os
import re
import time
from pathlib import Path
from typing import Literal
from unittest.mock import patch

from app.api.schemas import Input
from app.core.config import Settings
from app.core.private_files import private_directory, private_file
from app.intelligence.graph import digest
from app.intelligence.provider import PROMPT_VERSION, TASKS, StructuredProvider
from app.intelligence.scope_review import mixed_boundary, signed_phrases
from scripts.remaining_evaluation import Ledger
from scripts.research_scope import (
    ENDPOINT,
    FREEZE,
    MODEL,
    PROMPTS,
    Fragment,
    Segmentation,
    Verification,
    bind,
    sentence,
    sources,
    verify,
)
from scripts.score_scope import count, score, validate

LOG = "gf-l4-boundaries-def-20261217.jsonl"
TASK = "chooseBoundaries"
QUEST = (
    "Choose the best representation of each discussion. WHOLE keeps one action including "
    "its conditions. SEPARATE selects two independent phrases. SHARED copies the first word "
    "as a shared verb for two independent deliverables. Select only complete actions supported "
    "by the discussion. Keep all necessary conditions together. Never infer approval."
)
L5_LOG = "gf-l5-signed-boundary-def-20261217.jsonl"
Choice = Literal["WHOLE", "SEPARATE", "SHARED"]


class Choices(Input):
    D: Choice
    E: Choice
    F: Choice


def alternatives(text):
    left, right = re.split(" and ", text.rstrip("."), flags=re.I)
    return {
        "WHOLE": [[text.rstrip(".")]],
        "SEPARATE": [[left], [right]],
        "SHARED": [[left], [left.split()[0], right]],
    }


def menu(inputs):
    return {
        "cases": [
            dict(caseId=k, discussion=s["discussion"], alternatives=alternatives(s["discussion"]))
            for k, s in inputs.items()
        ]
    }


def materialize(inputs, chosen):
    return bind(
        inputs,
        Segmentation(
            actions=[
                Fragment(caseId=k, parts=p)
                for k, s in inputs.items()
                for p in alternatives(s["discussion"])[chosen[k]]
            ]
        ),
    )


def judge(inputs, atoms):
    return dict(
        cases=list(inputs.values()),
        atoms=[
            dict(
                atomId=a["atomId"],
                caseId=a["caseId"],
                action=sentence(inputs[a["caseId"]]["discussion"], a),
            )
            for a in atoms
        ],
    )


def local_choices(inputs):
    return {
        k: mixed_boundary(s["discussion"], *signed_phrases(s["signed"].values())) or "WHOLE"
        for k, s in inputs.items()
    }


def identity(local=False):
    return dict(
        dataset=FREEZE,
        model=MODEL,
        endpoint=ENDPOINT,
        prompt=PROMPT_VERSION,
        maximum=1 if local else 2,
        paidLimitUSD=0,
        promptsHash=digest([PROMPTS["judgeScope"]] if local else [QUEST, PROMPTS["judgeScope"]]),
    )


def run(settings, ledger, transport=None, *, local=False):
    if (
        ledger.values() != [identity(local)]
        or settings.ai_model != MODEL
        or settings.ai_endpoint != ENDPOINT
        or not settings.ai_enabled
        or PROMPT_VERSION != "guildflow-intelligence-17"
    ):
        raise ValueError("Unexpected study configuration")
    inputs = sources("DEF")
    maximum = identity(local)["maximum"]
    provider = StructuredProvider(settings, transport=transport, max_requests=maximum)

    def call(task, payload, schema):
        def before():
            if provider.trace["inputTokens"] + provider.trace["outputTokens"] >= 7200 * maximum:
                raise ValueError("Budget")
            ledger.append(dict(kind="RESERVED", task=task, inputHash=digest(payload)))
            print("Reserved", task, flush=True)

        provider.before_request = before
        response = provider.complete(task, payload, schema)
        if not provider.trace["usageComplete"]:
            raise ValueError("Usage")
        return response

    choice = output = None
    started = time.monotonic()
    with patch.dict(TASKS, {TASK: QUEST, "judgeScope": PROMPTS["judgeScope"]}):
        try:
            choice = (
                local_choices(inputs) if local else call(TASK, menu(inputs), Choices).model_dump()
            )
            atoms = materialize(inputs, choice)
            verdict = call("judgeScope", judge(inputs, atoms), Verification)
            output = dict(atoms=atoms, **verify(inputs, atoms, verdict))
        finally:
            ledger.append(
                dict(
                    kind="RESULT",
                    choice=choice,
                    output=output,
                    trace=provider.trace,
                    elapsedMs=round((time.monotonic() - started) * 1000),
                )
            )


def summary(path, *, local=False):
    if not path.is_file():
        raise ValueError("Missing ledger")
    ledger = Ledger(path, identity(local), resume=True)
    _, *reservations, result = ledger.values()
    inputs = sources("DEF")
    items = [] if local else [(TASK, menu(inputs))]
    choice = Choices.model_validate(result["choice"]).model_dump() if result["choice"] else None
    if local and choice != local_choices(inputs):
        raise ValueError("Local choices changed")
    if choice:
        atoms = materialize(inputs, choice)
        items.append(("judgeScope", judge(inputs, atoms)))
    trace = result["trace"]
    if (
        result["kind"] != "RESULT"
        or len(reservations) != count(trace["requests"])
        or reservations
        != [
            dict(kind="RESERVED", task=t, inputHash=digest(data))
            for t, data in items[: len(reservations)]
        ]
    ):
        raise ValueError("Reservation mismatch")
    info = dict(
        **identity(local),
        ledgerHead=ledger.rows[-1]["hash"],
        choice=choice,
        elapsedMs=count(result["elapsedMs"]),
        usageComplete=trace["usageComplete"] is True,
        **{
            k: count(trace[k])
            for k in ("requests", "inputTokens", "outputTokens", "latencyMs", "pacingMs")
        },
        http=[
            count(trace["httpByStage"][t]["httpStatus"])
            for t, _ in items
            if t in trace.get("httpByStage", {})
        ],
        stopped=result["output"] is None,
    )
    if not info["stopped"]:
        output = validate(inputs, result["output"])
        if (
            not choice
            or output["atoms"] != atoms
            or info["http"] != [200] * info["maximum"]
            or not info["usageComplete"]
            or len(reservations) != info["maximum"]
        ):
            raise ValueError("Verification failed")
        info.update(output=output, metrics=score([dict(panel="DEF", output=output)]))
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live-l4-free", action="store_true")
    mode.add_argument("--live-l5-free", action="store_true")
    mode.add_argument("--read-l5", action="store_true")
    args = parser.parse_args()
    base = private_directory(Path(os.environ["LOCALAPPDATA"]) / "GuildFlow" / "ai", operator=True)
    local = args.live_l5_free or args.read_l5
    path = base / (L5_LOG if local else LOG)
    if args.live_l4_free or args.live_l5_free:
        settings = Settings(_env_file=private_file(base / "groq.env"))
        if not settings.ai_api_key:
            raise ValueError("Free configuration required")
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
        run(settings, Ledger(path, identity(local)), local=local)
    print(json.dumps(summary(private_file(path), local=local), indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        raise SystemExit("Stopped: " + type(exc).__name__) from None
