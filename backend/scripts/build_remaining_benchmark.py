"""Build versioned engineering-authored synthetic cases, never model-generated labels."""

import json
from pathlib import Path

from app.intelligence.graph import digest

DOMAINS = [
    ("billing", "Export invoices as CSV", "finance-reviewer"),
    ("calendar", "Render a read-only internal calendar", "frontend-engineer"),
    ("onboarding", "Validate onboarding email fields", "frontend-engineer"),
    ("inventory", "Reject negative inventory quantities", "backend-engineer"),
    ("reporting", "Paginate the reporting endpoint", "backend-engineer"),
    ("access", "Deny cross-project document reads", "security-reviewer"),
    ("search", "Return exact matching task titles", "backend-engineer"),
    ("notifications", "Deduplicate notification deliveries", "integration-engineer"),
]
SCENARIOS = [
    "in-scope",
    "out-of-scope",
    "ambiguous",
    "contradiction",
    "multi-contributor",
    "productive",
    "deadlock",
    "missing-stakeholder",
    "stale-version",
    "rejected-proposal",
]


def build():
    cases = []
    for domain_index, (domain, requirement, party) in enumerate(DOMAINS):
        for scenario in SCENARIOS:
            case_id = f"gf2-{domain}-{scenario}"
            criterion = f"criterion:{domain}:v2"
            evidence = f"evidence:{domain}:r2"
            request = requirement + "."
            scope, intervene = "IN_SCOPE", False
            alignment, functional = "SUPPORTS", False
            conversation = [
                f"client: Please {requirement[0].lower() + requirement[1:]}.",
                f"{party}: I will provide the implementation for review.",
            ]
            evidence_text = (
                requirement + " is implemented in revision r2. Test execution not supplied."
            )
            expected_ids = ["R1"]
            if scenario == "out-of-scope":
                request = "Add a public mobile marketplace and payment bridge."
                scope, intervene, expected_ids = "OUT_OF_SCOPE", True, ["R2"]
                alignment, evidence_text = (
                    "DOES_NOT_SUPPORT",
                    "Only an unrelated documentation typo changed.",
                )
            elif scenario == "ambiguous":
                request = "Make the experience better."
                scope, intervene, expected_ids = "AMBIGUOUS", True, ["R3"]
                alignment, evidence_text = (
                    "INSUFFICIENT_EVIDENCE",
                    "PR title: improvements. No description.",
                )
            elif scenario == "contradiction":
                request = requirement + ", but remove the signed access restriction."
                scope, intervene = "OUT_OF_SCOPE", True
                expected_ids = ["R1", "R4"]
                alignment, evidence_text = (
                    "CONTRADICTS",
                    "The implementation explicitly disables the required behavior.",
                )
            elif scenario == "multi-contributor":
                request = requirement + "; coordinate its API and interface dependency."
                intervene, expected_ids = True, ["R1", "R5"]
                alignment, evidence_text = (
                    "PARTIALLY_SUPPORTS",
                    "The API portion is present; interface integration is missing.",
                )
            elif scenario == "productive":
                conversation += [
                    "client: The stated plan addresses the question; no mediator requested."
                ]
                functional = True
            elif scenario == "deadlock":
                conversation = [
                    "client: Keep the funded terms.",
                    f"{party}: I disagree with adding work.",
                    "client: We are blocked; please offer prospective options.",
                ]
                intervene = True
            elif scenario == "missing-stakeholder":
                conversation = [
                    "client: The affected contributor has not responded.",
                    "lead: Silence is not approval; ask for their preference.",
                ]
                intervene, alignment = True, "INSUFFICIENT_EVIDENCE"
            elif scenario == "stale-version":
                alignment, evidence_text = (
                    "INSUFFICIENT_EVIDENCE",
                    "Only obsolete revision r1 is available.",
                )
            elif scenario == "rejected-proposal":
                conversation = [
                    "lead: The advisory proposal was rejected.",
                    "client: Revise the prospective draft, preserve funded work.",
                ]
                intervene, alignment = True, "PARTIALLY_SUPPORTS"
            partition = (
                "development"
                if domain_index < 4
                else "validation"
                if domain_index < 7
                else "candidate-heldout"
            )
            cases.append(
                {
                    "id": case_id,
                    "partition": partition,
                    "scenario": scenario,
                    "domain": domain,
                    "projectId": "synthetic:" + domain,
                    "agreementVersion": "2",
                    "signedScope": requirement + ". Existing funded terms stay immutable. "
                    "Exclude public mobile marketplaces and bridges; retain access restrictions.",
                    "request": request,
                    "conversation": conversation,
                    "candidates": {
                        "R1": requirement,
                        "R2": "Add a public mobile marketplace and payment bridge",
                        "R3": "Make the experience better",
                        "R4": "Remove the signed access restriction",
                        "R5": "Coordinate the API and interface dependency",
                        "R6": "Pay an invented bonus",
                    },
                    "sources": [
                        {
                            "id": criterion,
                            "kind": "SIGNED_CRITERION",
                            "version": "2",
                            "text": requirement,
                        },
                        {
                            "id": evidence,
                            "kind": "PRIVATE_SYNTHETIC_CONTENT",
                            "version": "1" if scenario == "stale-version" else "2",
                            "text": evidence_text,
                        },
                    ],
                    "edges": [
                        {"source": criterion, "target": "obligation:" + domain, "kind": "CONTAINS"},
                        {
                            "source": "obligation:" + domain,
                            "target": "party:" + party,
                            "kind": "ASSIGNED_TO",
                        },
                    ],
                    "witness": {
                        "artifactRevision": "r2",
                        "evidenceRevision": "r1" if scenario == "stale-version" else "r2",
                        "criterionId": criterion,
                        "result": "PASS" if functional else "NOT_SUPPLIED",
                        "trust": "SYNTHETIC_TRUSTED_RUNNER_FIXTURE"
                        if functional
                        else "USER_CLAIM_NOT_ATTESTED",
                    },
                    "expected": {
                        "requirementIds": expected_ids,
                        "scope": scope,
                        "intervene": intervene,
                        "sourceIds": [criterion, evidence],
                        "affectedObligations": ["obligation:" + domain],
                        "affectedParties": ["party:" + party],
                        "alignment": alignment,
                        "functionalVerified": functional,
                        "consensus": False,
                        "unsupportedIds": ["R6"],
                        "missingEvidence": not functional,
                    },
                    "rationale": f"Engineering-authored {scenario} fixture. "
                    "Exact signed criterion and revision "
                    "control relevance; explicit participant records control consensus. "
                    "Only the marked synthetic attested witness supports functional verification.",
                    "labelSource": "ENGINEERING_AUTHORED_NOT_INDEPENDENTLY_HUMAN_VALIDATED",
                }
            )
    return {
        "schemaVersion": "guildflow-benchmark-2",
        "cases": cases,
        "existing18Cases": "development-exposed; unchanged in evaluation-cases.json",
        "limitations": [
            "Synthetic templated domain families; no population representativeness",
            "Candidate-heldout is frozen but known to its engineering author; "
            "no independent blind claim",
            "Requirement recovery uses closed candidate IDs, not free-form semantic extraction F1",
            "Functional trust markers are synthetic fixtures, not real CI attestations",
        ],
    }


def main():
    root = Path(__file__).parents[2] / "docs/ai"
    dataset = build()
    path = root / "benchmark-v2.json"
    if path.exists():
        raise SystemExit("FROZEN_BENCHMARK_EXISTS")
    path.write_text(json.dumps(dataset, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "datasetHash": digest(dataset),
        "schemaVersion": dataset["schemaVersion"],
        "partitions": {
            name: [case["id"] for case in dataset["cases"] if case["partition"] == name]
            for name in ["development", "validation", "candidate-heldout"]
        },
    }
    freeze["partitionHashes"] = {name: digest(ids) for name, ids in freeze["partitions"].items()}
    (root / "benchmark-v2-freeze.json").write_text(json.dumps(freeze, indent=2) + "\n")
    print(
        json.dumps(
            {
                "cases": len(dataset["cases"]),
                "datasetHash": freeze["datasetHash"],
                "partitions": {name: len(ids) for name, ids in freeze["partitions"].items()},
            }
        )
    )


if __name__ == "__main__":
    main()
