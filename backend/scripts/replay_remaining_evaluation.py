"""Offline post-pilot adapter/rubric review; never mutates the original live ledger."""

import hashlib
import json
from pathlib import Path

from scripts.remaining_evaluation import Ledger, Prediction, dataset, enforce, score


def main():
    root = Path(__file__).parents[2]
    data, freeze = dataset()
    cases = {case["id"]: case for case in data["cases"]}
    reports = []
    for name in ["remaining-validation-r1", "remaining-comparison-v2"]:
        path = root / "docs/ai/runs" / f"{name}.jsonl"
        identity = json.loads(path.read_text().splitlines()[0])["value"]
        ledger = Ledger(path, identity, resume=True)
        rows, changes = [], []
        for original in ledger.values():
            row = dict(original)
            if row.get("kind") == "RESULT" and row.get("rawPrediction"):
                try:
                    row["prediction"] = enforce(
                        Prediction.model_validate(row["rawPrediction"]),
                        cases[row["caseId"]],
                        row["configuration"],
                    )
                    row["status"] = "VALIDATED"
                except ValueError:
                    row["prediction"], row["status"] = None, "FAILED"
                if row != original:
                    changes.append({"caseId": row["caseId"], "configuration": row["configuration"]})
            rows.append(row)
        reports.append(
            {
                "ledger": str(path.relative_to(root)),
                "ledgerSha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "changedDerivedRows": changes,
                "metrics": score(rows, data["cases"]),
            }
        )
    report = {
        "kind": "OFFLINE_POST_PILOT_ADAPTER_AND_INFORMATION_CONDITIONED_RUBRIC_REVIEW",
        "modelRequests": 0,
        "originalLedgersAndSummariesModified": False,
        "datasetHash": freeze["datasetHash"],
        "harnessSha256": hashlib.sha256(
            (root / "backend/scripts/remaining_evaluation.py").read_bytes()
        ).hexdigest(),
        "limitations": [
            "Post-pilot correction, not an independent pre-registered experiment.",
            "C3 functional flag is derived by local fixture validation, not model quality.",
            "C0 missing-content abstention and no-witness C1/C2 use availability-aware labels.",
            "Only one comparison case per configuration; no effectiveness conclusion.",
            "Original failures, raw predictions and original metrics remain authoritative history.",
        ],
        "reports": reports,
    }
    destination = root / "docs/ai/runs/remaining-offline-rubric-review.json"
    destination.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"modelRequests": 0, "reports": len(reports)}))


if __name__ == "__main__":
    main()
