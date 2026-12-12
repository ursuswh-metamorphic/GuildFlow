"""One four-call project job; interrupted runs resume the same private checkpoint."""

import argparse
import json
import os
import subprocess
import time
from pathlib import Path
from uuid import uuid4

from scripts.acceptance_budget import (
    AcceptanceBudget,
    ProductAcceptanceBudget,
    ProjectFollowupBudget,
    private_root,
)
from scripts.operator_http import synthetic_session

PROJECT = "7ef0a3c1-6cb9-4920-b920-f957b51b782f"
ISSUE = "eb4e2bc8-d3fc-4b06-85ac-e64b4f4ccf74"
PREFIX = f"/api/v1/projects/{PROJECT}"
LEAD_STATEMENT = (
    "Owner-approved synthetic demo statement (Team Lead): I do not agree to add mobile "
    "onboarding or a scheduling calendar to the existing funded milestone. Please help us "
    "compare a separate new unfunded milestone with deferring this request. Budget, schedule, "
    "allocation and contributor consent remain unresolved. Preserve all existing signed "
    "and funded rights."
)


def api(client, method, route, body=None, key=None):
    if method != "GET" and route not in {
        PREFIX + "/intelligence/analyses",
        PREFIX + "/intelligence/discussion",
    }:
        raise RuntimeError("OPERATOR_MUTATION_NOT_ALLOWED")
    response = client.request(
        method, route, json=body, headers={"Idempotency-Key": key} if key else None
    )
    if not response.is_success:
        raise RuntimeError(f"API_{response.status_code}_{response.json().get('code', 'FAILED')}")
    return response.json()


def financial(view):
    return {k: view[k] for k in ["chainId", "escrow", "token", "summary", "milestones"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    approval = parser.add_mutually_exclusive_group(required=True)
    approval.add_argument("--owner-authorized-12-free-requests", action="store_true")
    approval.add_argument("--owner-authorized-followup-4", action="store_true")
    approval.add_argument("--owner-authorized-product-4", action="store_true")
    parser.add_argument("--preflight-only", action="store_true")
    parser.add_argument("--post-owner-approved-lead-statement", action="store_true")
    args = parser.parse_args()
    root = private_root()
    if args.owner_authorized_followup_4 or args.owner_authorized_product_4:
        root = root / (
            "product-4-20261212" if args.owner_authorized_product_4 else "followup-4-20261210"
        )
        root.mkdir(exist_ok=True)
    checkpoint = root / "project-checkpoint.json"
    budget = (
        ProductAcceptanceBudget(root / "budget.json")
        if args.owner_authorized_product_4
        else ProjectFollowupBudget(root / "budget.json")
        if args.owner_authorized_followup_4
        else AcceptanceBudget(root / "budget.json")
    )
    if (
        args.owner_authorized_followup_4 or args.owner_authorized_product_4
    ) and not budget.path.exists():
        budget.initialize()
    handle = os.open(root / "project.lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        if args.post_owner_approved_lead_statement:
            with synthetic_session("aevum-contributor-1-lead-1cd15772413e@example.com") as (c, _):
                overview = api(c, "GET", PREFIX + "/intelligence")
                if not any(e["message"] == LEAD_STATEMENT for e in overview["events"]):
                    project = api(c, "GET", PREFIX)
                    event = api(
                        c,
                        "POST",
                        PREFIX + "/intelligence/discussion",
                        {
                            "issueId": ISSUE,
                            "expectedSequence": overview["nextSequence"],
                            "baseVersion": project["activeVersion"],
                            "message": LEAD_STATEMENT,
                        },
                    )
                    print(json.dumps({"authenticatedLeadStatementSequence": event["sequence"]}))
                else:
                    print("Exact owner-approved statement already present; not duplicated")
            return
        reports = Path(__file__).parents[2] / "docs/ai/runs"
        for name in ["final-stage1-schema-corrected.json", "final-stage2-corrected.json"]:
            if json.loads((reports / name).read_text())["status"] != "PASSED":
                raise RuntimeError("STRUCTURAL_COMPONENT_GATE_NOT_PASSED")
        state = json.loads(checkpoint.read_text()) if checkpoint.exists() else {}
        if state.get("finished"):
            print("Existing result recorded; no provider call or enqueue repeated")
            return
        with synthetic_session("aevum-client-1cd15772413e@example.com") as (client, user):
            if args.preflight_only:
                overview = api(client, "GET", PREFIX + "/intelligence")
                print(
                    json.dumps(
                        {
                            "providerConfigured": overview["providerConfigured"],
                            "existingJobs": [
                                {"id": j["id"], "createdAt": j["createdAt"], "status": j["status"]}
                                for j in overview["analyses"]
                            ],
                        }
                    )
                )
                return
            project = api(client, "GET", PREFIX)
            if project["chainId"] != 44005 or not any(
                p["role"] == "CLIENT" and p["userId"] == user["id"] for p in project["parties"]
            ):
                raise RuntimeError("SYNTHETIC_CLIENT_PROJECT_MISMATCH")
            if not state:
                context = api(client, "GET", PREFIX + "/intelligence/context?issueId=" + ISSUE)
                overview = api(client, "GET", PREFIX + "/intelligence")
                if not overview["providerConfigured"]:
                    raise RuntimeError("PROVIDER_PAUSED")
                before = financial(api(client, "GET", PREFIX + "/settlement"))
                reservation = budget.reserve("project", "one authenticated project job", 4)
                state = {
                    "reservation": reservation,
                    "idempotencyKey": str(uuid4()),
                    "sequence": overview["nextSequence"],
                    "baseVersion": project["activeVersion"],
                    "before": before,
                    "contextHash": context["contextHash"],
                    "sourceCommit": subprocess.check_output(
                        ["git", "-c", "safe.directory=G:/GuildFlow", "rev-parse", "HEAD"],
                        cwd=Path(__file__).parents[2],
                        text=True,
                    ).strip(),
                }
                checkpoint.write_text(json.dumps(state, indent=2))
                (root / "project-input.json").write_text(json.dumps(context, indent=2))
            if not state.get("jobId"):
                job = api(
                    client,
                    "POST",
                    PREFIX + "/intelligence/analyses",
                    {
                        "issueId": ISSUE,
                        "expectedSequence": state["sequence"],
                        "baseVersion": state["baseVersion"],
                        "shareAuthorizedText": True,
                        "maxProviderRequests": 4,
                    },
                    state["idempotencyKey"],
                )
                state["jobId"] = job["id"]
                checkpoint.write_text(json.dumps(state, indent=2))
            for _ in range(57):
                overview = api(client, "GET", PREFIX + "/intelligence")
                job = next(j for j in overview["analyses"] if j["id"] == state["jobId"])
                print(json.dumps({"jobId": job["id"], "status": job["status"]}), flush=True)
                if job["status"] not in {"QUEUED", "RUNNING"}:
                    break
                time.sleep(10)
            if job["status"] in {"QUEUED", "RUNNING"}:
                raise RuntimeError("PENDING_RESUME_SAME_CHECKPOINT")
            (root / "project-output.json").write_text(json.dumps(job, indent=2))
            after = financial(api(client, "GET", PREFIX + "/settlement"))
            if after != state["before"]:
                raise RuntimeError("FINANCIAL_STATE_CHANGED")
            budget.finish(
                state["reservation"], job["trace"].get("requests", 0), job["status"], job["trace"]
            )
            state["finished"] = True
            checkpoint.write_text(json.dumps(state, indent=2))
            report = {
                "kind": "ACTUAL_AUTHENTICATED_GROQ_PROJECT_ACCEPTANCE",
                "projectId": PROJECT,
                "issueId": ISSUE,
                "jobId": job["id"],
                "status": job["status"],
                "sourceCommit": state.get("sourceCommit"),
                "errorCode": job["errorCode"],
                "model": job["model"],
                "promptVersion": job["promptVersion"],
                "trace": job["trace"],
                "contextHash": job["contextHash"],
                "financialStateUnchanged": True,
                "publicTransactionsSent": 0,
                "humanNegotiationComplete": False,
                "scopeLabel": job["result"]["analysis"]["scope"]["label"]
                if job["result"]
                else None,
                "when": job["result"]["when"]["decision"] if job["result"] else None,
                "recordedStages": [
                    key for key, value in job.get("stageResults", {}).items() if value is not None
                ],
            }
            filename = (
                "product-project.json"
                if args.owner_authorized_product_4
                else "final-project-followup.json"
                if args.owner_authorized_followup_4
                else "final-project.json"
            )
            (reports / filename).write_text(json.dumps(report, indent=2) + "\n")
            print(json.dumps(report))
            if job["status"] != "SUCCEEDED":
                raise SystemExit(1)
    finally:
        os.close(handle)
        (root / "project.lock").unlink()


if __name__ == "__main__":
    main()
