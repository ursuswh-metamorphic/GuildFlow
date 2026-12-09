"""Compute measured additional-call totals from preserved public trace metadata."""

import json
from pathlib import Path


def main():
    root = Path(__file__).parents[2] / "docs/ai/runs"
    names = [
        "final-stage1.json",
        "final-stage1-corrected.json",
        "final-stage1-schema-corrected.json",
        "final-stage2.json",
        "final-stage2-corrected.json",
        "final-project.json",
    ]
    rows = [json.loads((root / name).read_text()) for name in names]
    fields = ["requests", "inputTokens", "outputTokens", "latencyMs", "pacingMs"]
    totals = {field: sum(row["trace"].get(field, 0) for row in rows) for field in fields}
    report = {
        "kind": "COMPUTED_ACTUAL_ADDITIONAL_GROQ_TRACE_SUMMARY",
        "traceFiles": names,
        "totals": totals,
        "usageComplete": all(r["trace"].get("usageComplete", False) for r in rows),
        "failedHttpRequests": sum(r["trace"].get("lastHttpStatus", 200) != 200 for r in rows),
        "projectJobsSucceeded": 0,
        "projectJobsFailed": 1,
        "syntheticTimingCorrected": ["NO_INTERVENTION", "SURFACE_CONFLICT"],
        "semanticCompositionReview": "O4 invented binding authority; not accepted",
        "followupOwnerApprovedMaximum": 4,
        "followupObservedRequests": 0,
        "paidSpendAuthorizedUSD": 0,
        "billingReceiptIndependentlyVerified": False,
    }
    assert totals["requests"] == 9
    (root / "final-budget-summary.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
