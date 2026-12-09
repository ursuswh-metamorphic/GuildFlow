"""One owner-authorized approved test-project source diagnostic; never mutates the app."""

import argparse
import json
import os
from pathlib import Path

from app.core.config import Settings
from app.intelligence.policy import AgentPolicyBoundary
from app.intelligence.provider import PROMPT_VERSION, StructuredProvider
from app.intelligence.schemas import AnalysisOutput, GroundingOutput
from app.intelligence.service import grounding_input


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorize-approved-project-source", action="store_true")
    args = parser.parse_args()
    private = Path(os.environ["LOCALAPPDATA"]) / "GuildFlow/ai"
    output = private / "phase4-project-grounding-diagnostic.json"
    if not args.authorize_approved_project_source or output.exists():
        parser.error("One explicit request and a new private diagnostic file are required")
    snapshot = json.loads((private / "phase4-smoke-input.json").read_text(encoding="utf-8"))
    context = snapshot["context"]
    if context["projectId"] != "7ef0a3c1-6cb9-4920-b920-f957b51b782f":
        parser.error("Only the owner-approved test project snapshot is permitted")
    sources = [s for s in context["sources"] if s["kind"] == "DISCUSSION"]
    if (
        len(sources) != 1
        or "Synthetic owner-authorized AI smoke request:" not in sources[0]["text"]
    ):
        parser.error("Expected the single approved synthetic request source")
    source = sources[0]
    # A verbatim diagnostic candidate, not a fabricated successful AI extraction.
    analysis = AnalysisOutput.model_validate(
        {
            "requirements": [
                {
                    "id": "R1",
                    "statement": source["text"],
                    "classification": "FUNCTIONAL",
                    "citations": [
                        {
                            "sourceId": source["id"],
                            "start": 0,
                            "end": len(source["text"]),
                            "quote": source["text"],
                        }
                    ],
                    "uncertainties": [],
                }
            ],
            "relations": [],
            "questions": [],
            "scope": {
                "label": "INSUFFICIENT_INFORMATION",
                "explanation": "Isolated source diagnostic, not scope classification.",
                "agreementCitations": [],
                "affectedSourceIds": [],
            },
        }
    )
    AgentPolicyBoundary().analysis(analysis, context)
    settings = Settings(_env_file=private / "groq.env")
    if (
        settings.ai_endpoint != "https://api.groq.com/openai/v1"
        or settings.ai_model != "openai/gpt-oss-120b"
    ):
        parser.error("Only the approved Groq endpoint/model is permitted")
    provider = StructuredProvider(settings, capture_outputs=True, max_requests=1)
    report = {
        "kind": "REAL_PROJECT_SINGLE_SOURCE_GROUNDING_DIAGNOSTIC",
        "promptVersion": PROMPT_VERSION,
        "projectId": context["projectId"],
        "contextHash": snapshot["contextHash"],
        "candidateOrigin": "VERBATIM_OPERATOR_DIAGNOSTIC_NOT_AI_EXTRACTION",
        "financialMutations": 0,
        "completePipeline": False,
        "performanceMetricsPublished": False,
    }
    try:
        result = provider.complete("ground", grounding_input(context, analysis), GroundingOutput)
        AgentPolicyBoundary().grounding(analysis, result)
        report.update(status="SUCCEEDED", assessments=result.model_dump()["assessments"])
    except Exception:
        report.update(status="FAILED", errorCode="PROJECT_GROUNDING_DIAGNOSTIC_FAILED_REDACTED")
    report.update(trace=provider.trace)
    output.write_text(
        json.dumps(
            {
                **report,
                "input": grounding_input(context, analysis),
                "stageOutputs": provider.captured_outputs,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    Path("../docs/testing/phase4-project-grounding-diagnostic.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report))


if __name__ == "__main__":
    main()
