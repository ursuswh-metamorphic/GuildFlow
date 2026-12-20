"""Run pinned SocialMediator.act with replayed, inert decision outputs only."""

import ast
import asyncio
import json
import sys
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
AI = ROOT.parents[1] / "ai"
RUNS = AI / "runs"


def method(path):
    content = path.read_bytes().replace(b"\r\n", b"\n")
    if (
        sha256(content).hexdigest()
        != "ac683f72d0dbbe0d224c732e003b94efc4393a629bd3baecba8840a6b0cced45"
    ):
        raise ValueError("pin")
    (node,) = [
        n
        for n in ast.walk(ast.parse(content))
        if isinstance(n, ast.AsyncFunctionDef) and n.name == "act"
    ]
    env = {"Conversation": list}
    exec(compile(ast.Module([node], []), path.name, "exec"), env)  # noqa: S102 - reviewed pinned act only
    return env["act"]


def result(name):
    rows = [
        json.loads(line)["value"] for line in (RUNS / name).read_bytes().splitlines()
    ]
    return [
        r
        for r in rows
        if r["kind"] == "RESULT" and r["configuration"] in {"M0", "M1", "M2"}
    ]


def adapter(prediction):
    calls = []

    def when(_):
        calls.append("when")
        return prediction["intervene"]

    async def how(_):
        calls.append("how")
        return tuple(prediction["options"]), []

    return SimpleNamespace(
        id="mediator",
        response_type="separate",
        next_utterance=None,
        decide_when=when,
        decide_how=how,
        calls=calls,
    )


async def run(path):
    act = method(path)
    productive = result("remaining-comparison-v2.jsonl")
    (deadlock,) = result("remaining-mediation-deadlock-v2.jsonl")
    audit = json.loads((RUNS / "remaining-deadlock-offline-review.json").read_bytes())
    assert deadlock["status"] == "FAILED" and deadlock["prediction"] is None
    labels = {
        r["id"]: r for r in json.loads((AI / "benchmark-v2.json").read_bytes())["cases"]
    }
    scored = []
    for row in [*productive, deadlock]:
        pred = row["prediction"]
        truth = labels[row["caseId"]]["expected"]
        timing = pred["intervene"] if pred else None
        trace = row["trace"]
        scored.append(
            [
                row["configuration"],
                row["caseId"],
                row["status"],
                timing,
                truth["intervene"],
                timing == truth["intervene"],
                trace["requests"],
                trace["inputTokens"] + trace["outputTokens"],
                trace["latencyMs"],
            ]
        )
    (quiet,) = [r["prediction"] for r in productive if r["configuration"] == "M2"]
    corrected = audit["correctedAdapterOutput"]
    state = adapter(corrected)
    event = SimpleNamespace(participant_id="client")
    await act(state, labels[deadlock["caseId"]]["conversation"], event)
    prior = state.next_utterance
    state.decide_when = adapter(quiet).decide_when
    await act(state, labels[productive[0]["caseId"]]["conversation"], event)
    ctrl = adapter(quiet)
    await act(ctrl, labels[productive[0]["caseId"]]["conversation"], event)
    return {
        "live_archive_columns": [
            "arm",
            "case",
            "status",
            "timing",
            "expected",
            "exact",
            "requests",
            "tokens",
            "ms",
        ],
        "live_archive": scored,
        "offline_only": {
            "positive_calls": state.calls,
            "off_calls": ctrl.calls,
            "option_count": len(prior),
            "corrected_timing": corrected["intervene"]
            == labels[deadlock["caseId"]]["expected"]["intervene"],
            "same_instance_retains_prior_buffer": bool(prior)
            and state.next_utterance == prior,
            "fresh_instance_empty": ctrl.next_utterance is None,
            "ledger_matches_review_hash": sha256(
                (RUNS / "remaining-mediation-deadlock-v2.jsonl").read_bytes()
            ).hexdigest()
            == audit["ledgerSha256"],
        },
        "review_hash_after_crlf": sha256(
            (RUNS / "remaining-mediation-deadlock-v2.jsonl")
            .read_bytes()
            .replace(b"\r\n", b"\n")
            .replace(b"\n", b"\r\n")
        ).hexdigest()
        == audit["ledgerSha256"],
        "fresh_requests": 0,
    }


if __name__ == "__main__":
    output = asyncio.run(run(Path(sys.argv[1])))
    print(output)
    (ROOT / "np_results.json").write_bytes(
        (json.dumps(output, indent=2) + "\n").encode()
    )
