"""Explicitly authorized, bounded synthetic B0/B1/B2 runs. No DB or financial actions.

Does not run unless --authorize-api-spend and an enabled private provider config are supplied.
Draft labels never produce performance metrics. Human alignment is needed for extraction F1.
"""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

from app.core.config import Settings
from app.intelligence.graph import candidate_graph, digest, impact_paths
from app.intelligence.policy import AgentPolicyBoundary
from app.intelligence.provider import PROMPT_VERSION, ProviderUnavailable, StructuredProvider
from app.intelligence.schemas import AnalysisOutput, GroundingOutput
from app.intelligence.service import grounding_input, run_analysis


def synthetic_context(case):
    signed = case.get("signedScope", "REST API only. Web UI is excluded.")
    request = case.get("request") or "\n".join(case.get("discussion", []))
    sources = []
    if signed is not None:
        sources.append(
            {
                "id": "agreement:synthetic:scope",
                "kind": "AGREEMENT",
                "text": signed,
                "trust": "SIGNED",
                "version": "1",
                "effective_at": "SYNTHETIC",
                "observed_at": "SYNTHETIC",
            }
        )
    sources += [
        {
            "id": "event:synthetic:request",
            "kind": "DISCUSSION",
            "text": request,
            "trust": "USER_STATEMENT",
            "version": "1",
            "effective_at": None,
            "observed_at": "SYNTHETIC",
        }
    ]
    return {
        "projectId": "synthetic-evaluation-only",
        "focusIssueId": case["id"],
        "baseVersion": "1",
        "manifestHash": None,
        "sources": sources,
        "edges": [],
        "participants": [
            {"id": role, "role": "CLIENT" if role == "client" else "CONTRIBUTOR"}
            for role in ["client", "contributor-1", "contributor-2", "contributor-3"]
        ],
        "protectedMilestoneIds": ["synthetic-funded-api"],
        "estimates": {"cost": None, "schedule": None, "workload": None},
        "financialAuthority": "NONE; synthetic evaluation; no execution",
    }


def baseline(mode, context, provider):
    if mode == "B2":
        return run_analysis(context, provider)
    analysis = provider.complete("extract", {"context": context}, AnalysisOutput)
    if mode == "B0":
        # This ungated baseline is confined to this offline evaluation command.
        return {"analysis": analysis.model_dump(), "baseline": "UNGATED_EVALUATION_ONLY"}
    boundary = AgentPolicyBoundary()
    boundary.analysis(analysis, context)
    grounding = provider.complete("ground", grounding_input(context, analysis), GroundingOutput)
    boundary.grounding(analysis, grounding)
    graph = candidate_graph(context, analysis, grounding)
    return {
        "analysis": analysis.model_dump(),
        "grounding": grounding.model_dump(),
        "impacts": impact_paths(graph["nodes"], graph["edges"], analysis.scope.affectedSourceIds),
        "baseline": "GATED_GRAPH_WITHOUT_MEDIATION",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--case-id", default="out-of-scope")
    parser.add_argument("--max-requests", type=int, default=7)
    parser.add_argument(
        "--modes", nargs="+", choices=["B0", "B1", "B2"], default=["B0", "B1", "B2"]
    )
    parser.add_argument("--authorize-api-spend", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.authorize_api_spend or not 1 <= args.max_requests <= 12:
        parser.error("Explicit API-spend authorization and a 1..12 request cap are required")
    settings = Settings(_env_file=args.config)
    if not settings.ai_enabled:
        parser.error("Provider must be explicitly enabled in private configuration")
    dataset = json.loads((Path(__file__).parents[2] / "docs/ai/evaluation-cases.json").read_text())
    case = next((c for c in dataset["cases"] if c["id"] == args.case_id), None)
    if case is None or not ("request" in case or "discussion" in case):
        parser.error("Choose a textual reasoning case; deterministic guards have separate tests")
    reviewed = dataset["labelStatus"] == "HUMAN_REVIEWED" and bool(dataset["humanReviewer"])
    context = synthetic_context(case)
    report = {
        "kind": "REAL_PROVIDER_ATTEMPT_SYNTHETIC_EVALUATION",
        "caseId": case["id"],
        "labelStatus": dataset["labelStatus"],
        "model": settings.ai_model,
        "endpointHost": urlsplit(settings.ai_endpoint or "").hostname,
        "promptVersion": PROMPT_VERSION,
        "contextHash": digest(context),
        "input": context,
        "createdAt": datetime.now(UTC).isoformat(),
        "broadcasts": 0,
        "runs": [],
    }
    remaining = args.max_requests
    for mode in dict.fromkeys(args.modes):
        provider = StructuredProvider(settings, capture_outputs=True)
        original_complete = provider.complete

        def bounded_complete(task, data, schema, _complete=original_complete):
            nonlocal remaining
            if remaining == 0:
                raise ProviderUnavailable("EVALUATION_REQUEST_CAP")
            remaining -= 1
            return _complete(task, data, schema)

        provider.complete = bounded_complete
        try:
            result = baseline(mode, context, provider)
            expected = case["expected"].get("scope")
            scope_correct = result["analysis"]["scope"]["label"] == expected if expected else None
            report["runs"].append(
                {
                    "mode": mode,
                    "result": result,
                    "errorCode": None,
                    "scopeCorrect": scope_correct if reviewed else None,
                    "trace": provider.trace,
                    "stageOutputs": provider.captured_outputs,
                }
            )
        except Exception:
            report["runs"].append(
                {
                    "mode": mode,
                    "result": None,
                    "errorCode": "EVALUATION_FAILED_REDACTED",
                    "trace": provider.trace,
                    "stageOutputs": provider.captured_outputs,
                }
            )
    report["requestsConsumed"] = args.max_requests - remaining
    report["metrics"] = None  # A single case and unaligned extraction are not an F1 benchmark.
    report["successfulModelOutputs"] = sum(r["result"] is not None for r in report["runs"])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "caseId": case["id"],
                "requestsConsumed": report["requestsConsumed"],
                "runs": [{"mode": r["mode"], "errorCode": r["errorCode"]} for r in report["runs"]],
                "performanceMetricsPublished": False,
            }
        )
    )


if __name__ == "__main__":
    main()
