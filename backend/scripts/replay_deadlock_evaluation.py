"""Validate retained synthetic outputs offline; never retry a provider request."""

import hashlib
import json
from pathlib import Path

from scripts.remaining_evaluation import Ledger, dataset, enforce, infer, input_for, score


def main():
    root = Path(__file__).parents[2]
    path = root / "docs/ai/runs/remaining-mediation-deadlock-v2.jsonl"
    identity = json.loads(path.read_text().splitlines()[0])["value"]
    values = Ledger(path, identity, resume=True).values()
    original = next(row for row in values if row.get("kind") == "RESULT")
    data, _ = dataset()
    case = next(c for c in data["cases"] if c["id"] == original["caseId"])

    class CapturedOutputs:
        def complete(self, stage, _payload, schema):
            captured = next(row for row in original["stageOutputs"] if row["task"] == stage)
            return schema.model_validate(captured["output"])

    prediction = infer(CapturedOutputs(), input_for(case, "M2"), "M2")
    row = {**original, "prediction": enforce(prediction, case, "M2"), "status": "VALIDATED"}
    report = {
        "kind": "OFFLINE_CAPTURED_OUTPUT_ADAPTER_REPLAY_NOT_A_NEW_LIVE_SUCCESS",
        "modelRequests": 0,
        "originalStatus": original["status"],
        "originalError": original["errorCode"],
        "originalLedgerModified": False,
        "ledgerSha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "harnessSha256": hashlib.sha256(
            (root / "backend/scripts/remaining_evaluation.py").read_bytes()
        ).hexdigest(),
        "correctedAdapterOutput": prediction.model_dump(),
        "metrics": score([row], [case]),
        "semanticReview": [
            "O2 title says funded while its description says unfunded: contradictory suggestion.",
            "O2 client-only signing language omits required all-party commitments; not approved.",
            "Options require review; they are not votes, financial terms or executable actions.",
            "No quality, human consensus or new live acceptance follows from adapter validation.",
        ],
    }
    (root / "docs/ai/runs/remaining-deadlock-offline-review.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(
        json.dumps(
            {"modelRequests": 0, "retainedFailure": True, "options": len(prediction.options)}
        )
    )


if __name__ == "__main__":
    main()
