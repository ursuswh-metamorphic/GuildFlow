"""One bounded owner-requested proposal-preparation call. No governance writes.

Financial values below are agent-proposed review placeholders, not estimates,
owner-approved terms, a vote, a signature or an executable amendment.
"""

import argparse
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Literal

from pydantic import Field

from app.api.schemas import Input
from app.core.config import Settings
from app.intelligence.policy import AgentPolicyBoundary, PolicyViolation
from app.intelligence.provider import PROMPT_VERSION, StructuredProvider
from app.intelligence.service import extraction_context
from scripts.acceptance_budget import private_root
from scripts.operator_http import synthetic_session
from scripts.release_project_acceptance import ISSUE, PREFIX, financial


class Deliverable(Input):
    title: str = Field(min_length=1, max_length=160)
    acceptanceCriteria: list[str] = Field(min_length=1, max_length=6)
    dependencies: list[str] = Field(max_length=6)
    suggestedResponsibleParticipantId: str


class ReviewPreparation(Input):
    scope: str = Field(min_length=1, max_length=4000)
    deliverables: list[Deliverable] = Field(min_length=3, max_length=3)
    illustrativeBudgetUnits: Literal["2000000"]
    illustrativeSubmissionDeadline: Literal["2027-01-15T23:59:00Z"]
    assumptions: list[str] = Field(min_length=1, max_length=10)
    unresolvedDecisions: list[str] = Field(min_length=1, max_length=10)
    sourceIds: list[str] = Field(min_length=1, max_length=8)
    rationale: str = Field(min_length=1, max_length=2000)
    humanFinancialApproval: Literal[False]


def validate_preparation(output, context, participants):
    if not set(output.sourceIds) <= {s["id"] for s in context["sources"]}:
        raise PolicyViolation("FOREIGN_PROPOSAL_PREPARATION_SOURCE")
    if {d.suggestedResponsibleParticipantId for d in output.deliverables} != set(participants):
        raise PolicyViolation("FOREIGN_OR_MISSING_RESPONSIBILITY")
    AgentPolicyBoundary.mediation(
        SimpleNamespace(
            message=output.scope,
            questions=[output.rationale, *output.assumptions, *output.unresolvedDecisions],
            proposal=None,
            options=[
                SimpleNamespace(
                    title=d.title,
                    description="\n".join(
                        [*d.acceptanceCriteria, *d.dependencies],
                    ),
                )
                for d in output.deliverables
            ],
        ),
        context,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner-approved-option-one-preparation", action="store_true")
    args = parser.parse_args()
    if not args.owner_approved_option_one_preparation:
        parser.error("Owner preparation-only approval required")
    root = private_root() / "option-one-preparation-20261212"
    root.mkdir(exist_ok=True)
    marker = root / "reserved.json"
    if marker.exists():
        raise RuntimeError("PREPARATION_ALREADY_RESERVED_NO_AUTOMATIC_RETRY")
    with synthetic_session("aevum-client-1cd15772413e@example.com") as (client, _):
        project = client.get(PREFIX).json()
        state = client.get(PREFIX + "/intelligence").json()
        basis = next(
            j for j in state["analyses"] if j["id"] == "7b7f3d0e-7600-41bf-8dbf-f5bc2d380b69"
        )
        assert (
            basis["status"] == "SUCCEEDED"
            and basis["result"]["mediation"]["options"][0]["id"] == "O1"
        )
        preview = client.get(PREFIX + "/intelligence/context", params={"issueId": ISSUE}).json()
        assert preview["contextHash"] == basis["contextHash"]
        before = financial(client.get(PREFIX + "/settlement").json())
    contributors = sorted(
        [p for p in project["parties"] if p["role"] == "CONTRIBUTOR"],
        key=lambda p: (p["userId"] != project["leadUserId"], p["walletAddress"]),
    )
    assert len(contributors) == 3 and project["activeVersion"] == "1"
    allocations = [
        {"participantId": p["userId"], "payee": p["walletAddress"], "units": units}
        for p, units in zip(contributors, ["800000", "500000", "700000"], strict=True)
    ]
    context = extraction_context(preview["context"])
    assumptions = {
        "status": "AGENT_SUGGESTED_REVIEW_PLACEHOLDERS_NOT_APPROVED_OR_ESTIMATED",
        "newMilestoneOnly": True,
        "preserveExistingFundedRights": True,
        "illustrativeBudgetUnits": "2000000",
        "token": project["token"],
        "tokenDecimals": 6,
        "allocations": allocations,
        "illustrativeSubmissionDeadline": "2027-01-15T23:59:00Z",
        "reviewSeconds": "3600",
        "challengeSeconds": "60",
        "resolutionSeconds": "3600",
        "fallbackPayeeBps": "5000",
        "revenueSharingBeyondTranches": "NONE_PROPOSED",
        "suggestedScopeBoundary": (
            "Responsive web onboarding and in-app scheduling; no native app, "
            "external calendar OAuth or AI/wallet/payment changes"
        ),
        "responsibilities": (
            "Suggest mobile onboarding, in-app calendar, and integration/accessibility tests "
            "across the three existing contributor IDs; availability is unconfirmed"
        ),
        "decisionNeeded": (
            "Scope, criteria, dependencies, roles, date, price, allocations and timeout terms "
            "all require explicit human review"
        ),
    }
    payload = {
        "context": context,
        "approvedDirectionOnly": basis["result"]["mediation"]["options"][0],
        "reviewPlaceholders": assumptions,
    }
    (root / "input.json").write_text(json.dumps(payload, indent=2) + "\n")
    settings = Settings(_env_file=root.parent.parent / "groq.env")
    assert settings.ai_endpoint == "https://api.groq.com/openai/v1"
    assert settings.ai_model == "openai/gpt-oss-120b"
    settings = settings.model_copy(
        update={
            "ai_enabled": True,
            "ai_request_interval_seconds": 65,
            "ai_max_request_bytes": 24576,
            "ai_estimated_request_token_budget": 7200,
        }
    )
    provider = StructuredProvider(settings, capture_outputs=True, max_requests=1)

    def reserve():
        with marker.open("x") as stream:
            json.dump(
                {
                    "maximumRequests": 1,
                    "paidBudgetUSD": 0,
                    "purpose": "OPTION_ONE_PREPARATION_ONLY",
                },
                stream,
            )

    provider.before_request = reserve
    try:
        output = provider.complete("how", payload, ReviewPreparation)
        validate_preparation(output, context, [p["userId"] for p in contributors])
        (root / "output.json").write_text(json.dumps(output.model_dump(), indent=2) + "\n")
    finally:
        (root / "trace.json").write_text(json.dumps(provider.trace, indent=2) + "\n")
    with synthetic_session("aevum-client-1cd15772413e@example.com") as (client, _):
        after = financial(client.get(PREFIX + "/settlement").json())
        assert before == after
    repository = Path(__file__).parents[2]
    source = subprocess.check_output(
        [
            "git",
            "-c",
            f"safe.directory={repository.as_posix()}",
            "-C",
            str(repository),
            "rev-parse",
            "HEAD",
        ],
        text=True,
    ).strip()
    report = {
        "kind": "ACTUAL_GROQ_OPTION_ONE_PREPARATION",
        "sourceCommit": source,
        "basisJobId": basis["id"],
        "contextHash": basis["contextHash"],
        "promptVersion": PROMPT_VERSION,
        "model": settings.ai_model,
        "trace": provider.trace,
        "draft": output.model_dump(),
        "reviewPlaceholders": assumptions,
        "financialStateUnchanged": True,
        "governanceWrites": 0,
        "publicTransactions": 0,
        "approval": "DIRECTION_ONLY_FINANCIAL_TERMS_PENDING",
    }
    (repository / "docs/ai/runs/option-one-preparation.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(
        json.dumps(
            {
                "status": "PREPARED_NOT_SUBMITTED",
                "requests": provider.trace["requests"],
                "governanceWrites": 0,
                "financialStateUnchanged": True,
            }
        )
    )


if __name__ == "__main__":
    main()
