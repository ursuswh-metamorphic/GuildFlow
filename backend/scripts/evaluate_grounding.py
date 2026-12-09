"""One explicitly authorized synthetic grounding follow-up; never reads project data."""

import argparse
import json
from pathlib import Path

from app.core.config import Settings
from app.intelligence.policy import AgentPolicyBoundary
from app.intelligence.provider import (
    PROMPT_VERSION,
    StructuredProvider,
    citation_catalog,
    materialize_citations,
)
from app.intelligence.schemas import AnalysisOutput, GroundingOutput


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--authorize-free-request", action="store_true")
    args = parser.parse_args()
    if not args.authorize_free_request or args.output.exists():
        parser.error("One explicit Free Plan request and a new output file are required")
    previous = json.loads(args.input.read_text(encoding="utf-8"))
    context = previous["input"]
    if context["projectId"] != "synthetic-evaluation-only":
        parser.error("Only the wholly synthetic evaluation input is permitted")
    wire = next(s["output"] for s in previous["runs"][0]["stageOutputs"] if s["task"] == "extract")
    analysis = AnalysisOutput.model_validate(
        materialize_citations(wire, citation_catalog({"context": context}))
    )
    AgentPolicyBoundary().analysis(analysis, context)
    provider = StructuredProvider(
        Settings(_env_file=args.config), capture_outputs=True, max_requests=1
    )
    report = {
        "kind": "REAL_SYNTHETIC_GROUNDING_FOLLOWUP",
        "promptVersion": PROMPT_VERSION,
        "model": provider.settings.ai_model,
        "input": context,
        "candidate": analysis.model_dump(),
        "broadcasts": 0,
        "performanceMetricsPublished": False,
    }
    try:
        result = provider.complete(
            "ground", {"context": context, "candidates": analysis.model_dump()}, GroundingOutput
        )
        AgentPolicyBoundary().grounding(analysis, result)
        report.update(status="SUCCEEDED", assessments=result.model_dump()["assessments"])
    except Exception:
        report.update(status="FAILED", errorCode="GROUNDING_FOLLOWUP_FAILED_REDACTED")
    report.update(trace=provider.trace, stageOutputs=provider.captured_outputs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": report["status"],
                "trace": provider.trace,
                "assessments": report.get("assessments", []),
            }
        )
    )


if __name__ == "__main__":
    main()
