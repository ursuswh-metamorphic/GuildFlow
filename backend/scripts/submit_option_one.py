"""Owner-approved synthetic Lead: one unsigned milestone and advisory proposal.

No preference/vote/signature/activation/funding/transaction endpoint is allowed.
Uncertain responses are reconciled by fixed milestone ID and proposal marker.
"""

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from app.agreements.manifest import Milestone
from scripts.operator_http import synthetic_session
from scripts.release_project_acceptance import ISSUE, PREFIX, financial

JOB = "7b7f3d0e-7600-41bf-8dbf-f5bc2d380b69"
MARKER = "OWNER_APPROVED_OPTION_ONE_PROPOSAL_20261212"
MID = "0x" + "02" * 32
REVIEW = "/api/v1/intelligence/analyses/" + JOB + "/reviews"


def mutate(client, route, payload):
    if route not in {PREFIX + "/milestones", REVIEW}:
        raise RuntimeError("UNAUTHORIZED_GOVERNANCE_OPERATOR_ROUTE")
    response = client.post(route, json=payload)
    if not response.is_success:
        raise RuntimeError(f"GOVERNANCE_API_{response.status_code}")
    return response.json()


def approved_terms():
    return Milestone.model_validate(
        {
            "milestoneId": MID,
            "title": "Mobile onboarding and in-app scheduling — synthetic governance demo",
            "scope": (
                "New unfunded milestone only: responsive web onboarding and an in-app scheduling "
                "prototype, preserving Modern Guild. No native app, external calendar/OAuth, "
                "wallet, payment, AI or funded-milestone changes. Suggested responsibilities: "
                "Team Lead 0afca39e-7c91-43b6-998b-bbb1dd2d837d for onboarding; "
                "1c648f89-87e2-4e38-b434-dc307dab11c7 for calendar; "
                "cd93ae57-40e0-4295-b23d-bf8d458060bb for integration/accessibility verification. "
                "These are owner-reviewed demo suggestions, not individual participant consent."
            ),
            "acceptanceCriteria": (
                "Onboarding: Client reviews sequence/fields; complete/back/retry preserves input; "
                "390/768/1440 layouts, keyboard labels/focus and automated WCAG A/AA checks. "
                "Calendar: display/select/confirm synthetic slots, persist UTC with explicit "
                "timezone; reject unauthorized, duplicate and conflicting requests; loading/error/"
                "retry and mobile/keyboard support. Verification: functional browser E2E for both "
                "flows and unauthorized/duplicate paths; documented manual keyboard review, "
                "CI/screenshots and no settlement/evidence regression. Dependencies requiring "
                "confirmation: Client fields/copy/assets; auth/scheduling API, timezone, slot "
                "duration/ownership/collision policy; contributor availability and Client review. "
                "Do not assume existing funded onboarding or add resolver sign-off."
            ),
            "token": "0x456569838f1d43009a91eba4263147afd7233483",
            "budget": "2000000",
            "submissionDeadline": str(int(datetime(2027, 1, 15, 23, 59, tzinfo=UTC).timestamp())),
            "reviewSeconds": "3600",
            "challengeSeconds": "60",
            "resolutionSeconds": "3600",
            "allocations": [
                {"payee": payee, "amount": amount, "fallbackPayeeBps": "5000"}
                for payee, amount in [
                    ("0x0f12709ae4bb04d12ff4a40d8832ccefac5a3ff9", "800000"),
                    ("0x2cfa0c5219c3130e2b3e01b25cc89e13d8df057e", "500000"),
                    ("0xe59264f89ac10fa40e5e3e0aaf09e876014a6562", "700000"),
                ]
            ],
        }
    ).model_dump()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner-approved-unfunded-proposal-only", action="store_true")
    args = parser.parse_args()
    if not args.owner_approved_unfunded_proposal_only:
        parser.error("Explicit owner approval of the concrete unfunded proposal required")
    terms = approved_terms()
    root = Path(__file__).parents[2]
    with synthetic_session("aevum-contributor-1-lead-1cd15772413e@example.com") as (client, _):
        project = client.get(PREFIX).json()
        before = financial(client.get(PREFIX + "/settlement").json())
        overview = client.get(PREFIX + "/intelligence").json()
        job = next(j for j in overview["analyses"] if j["id"] == JOB)
        assert project["activeVersion"] == "1" and project["token"] == terms["token"]
        assert project["leadUserId"] == "0afca39e-7c91-43b6-998b-bbb1dd2d837d"
        assert job["status"] == "SUCCEEDED"
        assert MID not in {m["milestoneId"] for m in before["milestones"]}
        proposals = client.get(PREFIX + "/proposals", params={"limit": 100}).json()
        assert not proposals["nextCursor"]
        existing = [p for p in proposals["items"] if MARKER in p["rationale"]]
        assert len(existing) <= 1
        if existing:
            proposal = existing[0]
            assert proposal["changes"]["milestones"] == [terms]
            draft = next(
                d
                for d in client.get(PREFIX + "/milestones").json()["items"]
                if d["milestone"]["milestoneId"] == MID
            )
            recovered = True
        else:
            preview = client.get(PREFIX + "/intelligence/context", params={"issueId": ISSUE}).json()
            assert preview["contextHash"] == job["contextHash"]
            drafts = client.get(PREFIX + "/milestones", params={"limit": 100}).json()
            assert not drafts["nextCursor"]
            prior = [d for d in drafts["items"] if d["milestone"]["milestoneId"] == MID]
            assert len(prior) <= 1
            if prior:
                draft = prior[0]
                assert draft["milestone"] == terms
            else:
                draft = mutate(
                    client, PREFIX + "/milestones", {"expectedRevision": 0, "milestone": terms}
                )
            proposal = mutate(
                client,
                REVIEW,
                {
                    "expectedContextHash": job["contextHash"],
                    "decision": "SUBMIT",
                    "reviewed": True,
                    "proposal": {
                        "type": "AMENDMENT",
                        "baseVersion": "1",
                        "changes": {"milestones": [terms]},
                        "rationale": MARKER + ": owner-authorized synthetic Team Lead submission. "
                        "Actual analysis " + JOB + "; actual one-call preparation and semantic "
                        "curation in docs/ai/OPTION_ONE_PROPOSAL_REVIEW.md. New unfunded work "
                        "only; affected existing three contributors, no funded/shared edits. "
                        "Source: signed agreement scope/criteria and discussion events 8/9. "
                        "Owner approved these test terms for advisory submission only; "
                        "participant consent, votes, signatures, activation and funding "
                        "remain ungranted. Feasibility/availability/dependency details "
                        "require review.",
                    },
                },
            )
            recovered = False
        assert proposal["status"] == "OPEN" and proposal["advisoryOnly"] is True
        assert proposal["votes"] == [] and len(proposal["electorate"]) == 3
        after = financial(client.get(PREFIX + "/settlement").json())
        assert after == before
        final_overview = client.get(PREFIX + "/intelligence").json()
        assert overview["events"] == final_overview["events"]
        assert overview["issues"] == final_overview["issues"]
    report = {
        "kind": "OWNER_AUTHORIZED_SYNTHETIC_TEAM_LEAD_GOVERNANCE_SUBMISSION",
        "basisJobId": JOB,
        "milestoneDraft": draft,
        "proposal": proposal,
        "recoveredExisting": recovered,
        "approvalScope": "UNFUNDED_ADVISORY_PROPOSAL_ONLY",
        "authenticatedIndependentHumans": False,
        "ownerDelegatedDemoAction": True,
        "financialStateUnchanged": True,
        "discussionPreferencesUnchanged": True,
        "newVotes": 0,
        "newSignatures": 0,
        "activation": False,
        "funding": False,
        "publicTransactions": 0,
    }
    (root / "docs/ai/runs/option-one-governance.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(
        json.dumps(
            {
                "status": proposal["status"],
                "proposalId": proposal["id"],
                "financialStateUnchanged": True,
                "votes": 0,
                "publicTransactions": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
