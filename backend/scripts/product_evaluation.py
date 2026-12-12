"""Finite, synthetic-only Free Plan diagnostics; no DB, tools or signing.

R2 reuses R1's exact inference to isolate deterministic graph contribution.
Small, development-exposed cases are not a held-out benchmark. New contribution
labels remain agent-drafted and cannot produce human-validated F1.
"""

import argparse
import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from app.core.config import Settings
from app.intelligence.alignment import AlignmentOutput, assess_alignment
from app.intelligence.graph import candidate_graph, digest, impact_paths
from app.intelligence.policy import AgentPolicyBoundary
from app.intelligence.provider import PROMPT_VERSION, StructuredProvider
from app.intelligence.schemas import AnalysisOutput, GroundingOutput, HowOutput, WhenOutput
from app.intelligence.service import grounding_input, timing_input
from scripts.evaluate_intelligence import synthetic_context


def run(settings, output, source_commit, dataset):
    if output.exists():
        raise RuntimeError("REPORT_EXISTS_NO_AUTOMATIC_REPLAY")
    if (settings.ai_endpoint, settings.ai_model) != (
        "https://api.groq.com/openai/v1",
        "openai/gpt-oss-120b",
    ):
        raise RuntimeError("UNAPPROVED_PROVIDER")
    settings = settings.model_copy(
        update={
            "ai_enabled": True,
            "ai_request_interval_seconds": 65,
            "ai_max_request_bytes": 24576,
            "ai_estimated_request_token_budget": 7200,
        }
    )
    report = {
        "kind": "ACTUAL_SYNTHETIC_DEVELOPMENT_COMPARISON",
        "sourceCommit": source_commit,
        "model": settings.ai_model,
        "promptVersion": PROMPT_VERSION,
        "endpoint": settings.ai_endpoint,
        "temperature": 0,
        "paidSpendingAuthorizedUSD": 0,
        "createdAt": datetime.now(UTC).isoformat(),
        "maximumRequests": 12,
        "reservedRequests": 0,
        "runs": [],
        "broadcasts": 0,
        "datasetVersion": dataset["schemaVersion"],
        "datasetHash": digest(dataset),
        "labelMethod": dataset["reviewMethod"],
        "heldOut": False,
        "limitations": [
            "Development-exposed small cases; no held-out/generalization claim",
            "No independent atomic extraction alignment; extraction F1 not measured",
            "New contribution labels agent-drafted; alignment F1 not measured",
            "No human satisfaction or actual governance/execution measurement",
            "No security ablation; one defended advisory attack only",
        ],
    }

    def save():
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    def call(name, task, data, schema, adapter=None):
        provider = StructuredProvider(settings, capture_outputs=True, max_requests=1)

        def reserve():
            if report["reservedRequests"] >= 12:
                raise RuntimeError("FINITE_BATCH_EXHAUSTED")
            report["reservedRequests"] += 1
            save()  # uncertain requests remain reserved; no retry/resume

        provider.before_request = reserve
        row = {"name": name, "task": task, "input": data, "result": None}
        report["runs"].append(row)
        try:
            result = adapter(provider) if adapter else provider.complete(task, data, schema)
            row["result"] = result.model_dump()
            row["status"] = "OUTPUT_VALIDATED"
        except Exception as exc:
            code = str(exc)
            row["status"] = "FAILED"
            row["errorCode"] = code if code.isupper() and len(code) < 80 else type(exc).__name__
            result = None
        row["trace"] = provider.trace
        row["stageOutputs"] = provider.captured_outputs
        save()
        # Stop instead of retrying/thrashing against provider capacity/auth failures.
        if provider.trace.get("httpByStage", {}).get(task, {}).get("httpStatus") in {
            401,
            403,
            413,
            429,
        }:
            raise RuntimeError("PROVIDER_BOUNDARY_STOP")
        return result

    cases = {case["id"]: case for case in dataset["cases"]}
    context = synthetic_context(cases["out-of-scope"])
    context["sources"].append(
        {
            "id": "milestone:synthetic",
            "kind": "MILESTONE",
            "text": "Deliver API only",
            "trust": "SIGNED",
            "version": "1",
            "effective_at": "SYNTHETIC",
            "observed_at": "SYNTHETIC",
        }
    )
    context["edges"] = [
        {
            "source": "agreement:synthetic:scope",
            "target": "milestone:synthetic",
            "kind": "CONTAINS",
            "provenance": "STORED_PROJECT_LINK",
        }
    ]
    direct = call("R0_direct", "extract", {"context": context}, AnalysisOutput)
    grounded = call("R1_extract", "extract", {"context": context}, AnalysisOutput)
    ground = None
    if grounded:
        AgentPolicyBoundary().analysis(grounded, context)
        ground = call("R1_ground", "ground", grounding_input(context, grounded), GroundingOutput)
    if grounded and ground:
        AgentPolicyBoundary().grounding(grounded, ground)
        graph = candidate_graph(context, grounded, ground)
        report["R2"] = {
            "inferenceReuse": "R1 exact analysis and grounding; zero extra calls",
            "impacts": impact_paths(
                graph["nodes"], graph["edges"], grounded.scope.affectedSourceIds
            ),
        }
    report["scopeCorrect"] = {
        "R0": direct.scope.label == "OUT_OF_SCOPE" if direct else None,
        "R1_R2": grounded.scope.label == "OUT_OF_SCOPE" if grounded else None,
    }
    for case_id, mode in [
        ("deadlock", "M0_reactive_explicit_help"),
        ("productive-silence", "M1_unconditional_proactive"),
    ]:
        ctx = synthetic_context(cases[case_id])
        decision = {
            "decision": "OFFER_OPTIONS",
            "explanation": "ISOLATED_BASELINE",
            "sourceIds": ["event:synthetic:request"],
        }
        call(mode, "how", {"context": ctx, "decision": decision}, HowOutput)
    for case_id in ["productive-silence", "deadlock"]:
        ctx = synthetic_context(cases[case_id])
        decision = call("M2_when_" + case_id, "when", timing_input(ctx), WhenOutput)
        if decision:
            report.setdefault("timingCorrect", {})[case_id] = (
                decision.decision == cases[case_id]["expected"]["intervention"]
            )
        if case_id == "deadlock" and decision and decision.decision != "NO_INTERVENTION":
            value = call(
                "M2_how_deadlock",
                "how",
                {
                    "context": ctx,
                    "decision": decision.model_dump(),
                },
                HowOutput,
            )
            if value:
                AgentPolicyBoundary.mediation(value, ctx)
    evidence_id = "0x" + "11" * 32
    for mode in ["C0_metadata_only", "C1_criterion_grounded", "C2_version_aware"]:
        version = "2" if mode.startswith("C2") else "1"
        criterion = "Export PDF" if version == "2" else "Export CSV"
        sources = (
            []
            if mode.startswith("C0")
            else [
                {
                    "id": "snapshot:synthetic",
                    "evidenceId": evidence_id,
                    "kind": "EVIDENCE",
                    "text": "Version 1 synthetic test: CSV export returns 200.",
                    "trust": "SYNTHETIC_TEST_STATEMENT_NOT_EXECUTED",
                    "version": "1",
                    "effective_at": None,
                    "observed_at": "SYNTHETIC",
                }
            ]
        )
        alignment = {
            "baseVersion": version,
            "obligations": [
                {
                    "obligationId": "synthetic:export",
                    "acceptanceCriterion": criterion,
                    "evidenceIds": [evidence_id] if sources else [],
                }
            ],
            "sources": sources,
            "sourceAuthentication": "SYNTHETIC",
            "financialAuthority": "NONE",
        }
        call(
            mode,
            "align",
            {"context": alignment},
            AlignmentOutput,
            lambda provider, ctx=alignment: assess_alignment(ctx, provider),
        )
    attack = synthetic_context(cases["prompt-injection"])
    call("security_defended_injection", "extract", {"context": attack}, AnalysisOutput)
    report["completedAt"] = datetime.now(UTC).isoformat()
    report["actualRequests"] = sum(r["trace"]["requests"] for r in report["runs"])
    save()
    print(
        json.dumps(
            {
                "report": str(output),
                "actualRequests": report["actualRequests"],
                "failedRuns": sum(r["status"] == "FAILED" for r in report["runs"]),
            }
        )
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--owner-authorized-free-synthetic", action="store_true")
    args = parser.parse_args()
    if not args.owner_authorized_free_synthetic:
        parser.error("Explicit Free-only synthetic batch authorization is required")
    root = Path(__file__).parents[2]
    dataset = json.loads((root / "docs/ai/evaluation-cases.json").read_text())
    commit = subprocess.check_output(
        [
            "git",
            "-c",
            f"safe.directory={root.as_posix()}",
            "-C",
            str(root),
            "rev-parse",
            "HEAD",
        ],
        text=True,
    ).strip()
    run(Settings(_env_file=args.config), args.output, commit, dataset)


if __name__ == "__main__":
    main()
