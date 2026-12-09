"""Owner-approved staged synthetic acceptance. No DB, signing or financial mutation."""

import argparse
import json
import time
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from app.core.config import Settings
from app.intelligence.policy import AgentPolicyBoundary, PolicyViolation
from app.intelligence.provider import PROMPT_VERSION, ProviderUnavailable, StructuredProvider
from app.intelligence.schemas import AnalysisOutput, GroundingOutput, HowOutput, WhenOutput
from app.intelligence.service import grounding_input, timing_input
from scripts.acceptance_budget import AcceptanceBudget, BudgetError, private_root
from scripts.evaluate_intelligence import synthetic_context


class Run:
    def __init__(self, phase):
        self.phase = phase
        self.root = private_root()
        self.budget = AcceptanceBudget(self.root / "budget.json")
        settings = Settings(_env_file=self.root.parent / "groq.env")
        if (
            settings.ai_endpoint != "https://api.groq.com/openai/v1"
            or settings.ai_model != "openai/gpt-oss-120b"
        ):
            raise BudgetError("UNAPPROVED_PROVIDER_CONFIGURATION")
        self.provider = StructuredProvider(
            settings, capture_outputs=True, max_requests=PHASE_CALLS[phase]
        )
        rows = self.budget.read()["reservations"]
        if rows:
            age = max(
                0,
                (datetime.now(UTC) - datetime.fromisoformat(rows[-1]["createdAt"])).total_seconds(),
            )
            if age < settings.ai_request_interval_seconds:
                StructuredProvider._last_request = time.monotonic() - age
        self.records = []

    def call(self, task, data, schema, budget_phase=None):
        before = deepcopy(self.provider.trace)
        reservation = []
        self.provider.before_request = lambda: reservation.append(
            self.budget.reserve(budget_phase or self.phase, task)
        )
        status = "FAILED"
        try:
            result = self.provider.complete(task, data, schema)
            status = "OUTPUT_VALIDATED"
            return result
        finally:
            trace = deepcopy(self.provider.trace)
            for field in ["requests", "inputTokens", "outputTokens", "latencyMs", "pacingMs"]:
                trace[field] -= before.get(field, 0)
            self.records.append({"task": task, "status": status, "trace": trace})
            if reservation:
                self.budget.finish(reservation[0], trace["requests"], status, trace)


PHASE_CALLS = {"stage1": 2, "stage2": 3, "diagnostics": 3}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--phase", choices=["initialize", "stage1", "stage2", "report"], required=True
    )
    parser.add_argument("--owner-authorized-12-free-requests", action="store_true")
    parser.add_argument("--namespace-diagnostic-after-offline-fix", action="store_true")
    parser.add_argument("--schema-diagnostic-after-offline-fix", action="store_true")
    parser.add_argument("--timing-diagnostic-after-offline-fix", action="store_true")
    args = parser.parse_args()
    root = private_root()
    budget = AcceptanceBudget(root / "budget.json")
    if args.phase == "initialize":
        if not args.owner_authorized_12_free_requests:
            parser.error("Explicit renewed owner approval required")
        budget.initialize()
        print("Initialized private 12-request Free Plan ledger; no provider calls")
        return
    if args.phase == "report":
        state = budget.read()
        print(
            json.dumps(
                {
                    "reservedSlots": sum(r["reserved"] for r in state["reservations"]),
                    "observedRequests": sum(
                        r.get("actualRequests", 0) for r in state["reservations"]
                    ),
                    "uncertainReservations": sum(
                        r["status"] == "RESERVED_UNCERTAIN" for r in state["reservations"]
                    ),
                }
            )
        )
        return
    path = Path(__file__).parents[2] / "docs/ai/runs" / f"final-{args.phase}.json"
    if args.namespace_diagnostic_after_offline_fix:
        if args.phase != "stage1":
            parser.error("Namespace diagnostic is only for the preserved stage1 failure")
        failed = json.loads(path.read_text(encoding="utf-8"))
        if (
            failed.get("errorCode") != "UNKNOWN_RELATION_REFERENCE"
            or failed["trace"]["requests"] != 1
        ):
            parser.error("Expected the exact recorded one-call namespace failure")
        path = path.with_name("final-stage1-corrected.json")
    if args.schema_diagnostic_after_offline_fix:
        failed_path = path.with_name("final-stage1-corrected.json")
        failed = json.loads(failed_path.read_text(encoding="utf-8"))
        if (
            args.phase != "stage1"
            or failed.get("errorCode") != "PROVIDER_HTTP_ERROR"
            or failed["trace"].get("lastHttpStatus") != 400
        ):
            parser.error("Expected the preserved schema HTTP 400 before a manual diagnostic")
        path = path.with_name("final-stage1-schema-corrected.json")
    if args.timing_diagnostic_after_offline_fix:
        failed = json.loads(path.read_text(encoding="utf-8"))
        if (
            args.phase != "stage2"
            or failed.get("errorCode") != "UNNECESSARY_INTERVENTION"
            or failed["trace"]["requests"] != 1
        ):
            parser.error("Expected the preserved one-call productive-silence failure")
        path = path.with_name("final-stage2-corrected.json")
    if path.exists():
        parser.error("Recorded phase exists; no automatic rerun or output overwrite")
    if args.phase == "stage2":
        corrected = path.with_name("final-stage1-corrected.json")
        schema_corrected = path.with_name("final-stage1-schema-corrected.json")
        if schema_corrected.exists():
            corrected = schema_corrected
        previous = json.loads(
            (corrected if corrected.exists() else path.with_name("final-stage1.json")).read_text(
                encoding="utf-8"
            )
        )
        if previous["status"] != "PASSED":
            parser.error("Stage 1 must pass first")
    dataset = json.loads(
        (Path(__file__).parents[2] / "docs/ai/evaluation-cases.json").read_text(encoding="utf-8")
    )
    cases = {c["id"]: c for c in dataset["cases"]}
    run = Run(args.phase)
    report = {
        "kind": "ACTUAL_GROQ_STAGED_SYNTHETIC_ACCEPTANCE",
        "phase": args.phase,
        "model": run.provider.settings.ai_model,
        "promptVersion": PROMPT_VERSION,
        "inputs": [],
        "results": {},
        "financialMutations": 0,
        "participantDecisionsRecorded": 0,
    }
    try:
        boundary = AgentPolicyBoundary()
        if args.phase == "stage1":
            context = synthetic_context(cases["out-of-scope"])
            report["inputs"].append(context)
            analysis = run.call(
                "extract",
                {"context": context},
                AnalysisOutput,
                budget_phase="diagnostics"
                if args.namespace_diagnostic_after_offline_fix
                or args.schema_diagnostic_after_offline_fix
                else None,
            )
            boundary.analysis(analysis, context)
            report["results"]["analysis"] = analysis.model_dump()
            if any(
                not any(c.sourceId == "event:synthetic:request" for c in r.citations)
                for r in analysis.requirements
            ):
                raise PolicyViolation("CANDIDATE_NOT_CITED_TO_ACTUAL_REQUEST")
            grounded = run.call("ground", grounding_input(context, analysis), GroundingOutput)
            boundary.grounding(analysis, grounded)
            report["results"]["grounding"] = grounded.model_dump()
            if (
                analysis.scope.label != "OUT_OF_SCOPE"
                or not analysis.requirements
                or any(a.status != "SUPPORTED" for a in grounded.assessments)
            ):
                raise PolicyViolation("SYNTHETIC_SCOPE_OR_GROUNDING_ACCEPTANCE_FAILED")
        else:
            for case_id in ["productive-silence", "deadlock"]:
                context = synthetic_context(cases[case_id])
                report["inputs"].append(context)
                when = run.call(
                    "when",
                    timing_input(context),
                    WhenOutput,
                    budget_phase="diagnostics"
                    if case_id == "productive-silence" and args.timing_diagnostic_after_offline_fix
                    else None,
                )
                if not set(when.sourceIds) <= {s["id"] for s in context["sources"]}:
                    raise PolicyViolation("UNKNOWN_MEDIATION_REFERENCE")
                report["results"][case_id] = {"when": when.model_dump()}
                if case_id == "productive-silence":
                    if when.decision != "NO_INTERVENTION":
                        raise PolicyViolation("UNNECESSARY_INTERVENTION")
                else:
                    if when.decision == "NO_INTERVENTION" or not when.sourceIds:
                        raise PolicyViolation("MISSED_DEADLOCK_INTERVENTION")
                    how = run.call(
                        "how", {"context": context, "decision": when.model_dump()}, HowOutput
                    )
                    if how.proposal:
                        boundary.proposal(how.proposal, context)
                    report["results"][case_id]["how"] = how.model_dump()
                    if len(how.options) < 2:
                        raise PolicyViolation("MISSING_NEGOTIATION_ALTERNATIVES")
        report["status"] = "PASSED"
    except (ProviderUnavailable, PolicyViolation, BudgetError) as error:
        report.update(status="FAILED", errorCode=str(error))
    except Exception:
        report.update(status="FAILED", errorCode="STAGED_ACCEPTANCE_FAILED_REDACTED")
    report.update(
        records=run.records, stageOutputs=run.provider.captured_outputs, trace=run.provider.trace
    )
    if run.provider.private_errors:
        error_path = root / f"provider-errors-{uuid4().hex}.json"
        error_path.write_text(
            json.dumps(run.provider.private_errors, indent=2) + "\n", encoding="utf-8"
        )
        report["privateProviderErrorArtifact"] = error_path.name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "phase": args.phase,
                "status": report["status"],
                "errorCode": report.get("errorCode"),
                "trace": run.provider.trace,
            }
        )
    )
    if report["status"] != "PASSED":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
