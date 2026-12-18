"""Actual PG/SMTP/Anvil payments; GitHub source API is an explicit synthetic HTTP fixture."""

import copy
import json
import os
import subprocess
import time
from pathlib import Path
from uuid import uuid4

import httpx
import pytest
from conftest import CHAIN_RPC_URL, ORIGIN, manifest_for, setup_team
from eth_abi import encode
from eth_utils import to_checksum_address
from pydantic import SecretStr
from test_agreement_api import typed_signature
from test_github_evidence import GithubHTTPFixture, oauth
from test_registry_e2e import SMTPInbox

from app.agreements.chain import RegistryRPC, selector
from app.integrations.github import GithubClient


@pytest.mark.skipif(
    not os.getenv("GUILDFLOW_RUN_CHAIN_E2E"),
    reason="Enable actual Anvil/SMTP payment integration explicitly",
)
@pytest.mark.parametrize("unanimous_acceptance", [False, True], ids=["dispute", "all-accepted"])
def test_evidence_protected_payments_amendments_partial_dispute_and_fallback(
    api, unanimous_acceptance
):
    root = Path(__file__).parents[2]
    deployed = subprocess.run(
        ["node", "scripts/deploy-local-registry.mjs"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    deployment = json.loads(deployed.stdout)
    assert deployment["chainId"] == 31337
    s = api.state.settings
    for field, key in [
        ("registry_address", "registry"),
        ("registry_code_hash", "registryCodeHash"),
        ("escrow_address", "escrow"),
        ("escrow_code_hash", "escrowCodeHash"),
        ("evidence_address", "evidence"),
        ("evidence_code_hash", "evidenceCodeHash"),
        ("token_address", "token"),
    ]:
        setattr(s, field, deployment[key])
    s.smtp_host = "127.0.0.1"
    s.smtp_port = int(os.getenv("GUILDFLOW_TEST_SMTP_PORT", "11025"))
    s.smtp_starttls = False
    api.state.registry = RegistryRPC(s)
    api.state.mailer = SMTPInbox(s)
    s.github_app_id = 123
    s.github_client_id = "SYNTHETIC_CLIENT"
    s.github_client_secret = SecretStr("SYNTHETIC_OAUTH_SECRET")
    github_fixture = GithubHTTPFixture()
    api.state.github.close()
    api.state.github = GithubClient(s, httpx.MockTransport(github_fixture))
    api.state.github.app_token = lambda: "SYNTHETIC_APP_JWT"
    http = httpx.Client(timeout=10, follow_redirects=False)

    def rpc(method, params):
        response = http.post(
            CHAIN_RPC_URL,
            json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
        ).json()
        assert "error" not in response, response.get("error")
        return response["result"]

    assert rpc("eth_chainId", []) == "0x7a69"
    report = {
        "kind": "LOCAL_ANVIL_POSTGRES_SMTP_PROTECTED_PAYMENT",
        "synthetic": True,
        "chainId": 31337,
        "githubTransport": "EXPLICIT_HTTP_MOCK_FIXTURE_NOT_LIVE_GITHUB",
        "deployment": deployment,
        "transactions": [],
        "status": "RUNNING",
        "productionUIImplemented": False,
    }

    def mined(tx_hash, action):
        end = time.monotonic() + 35
        while time.monotonic() < end:
            receipt = rpc("eth_getTransactionReceipt", [tx_hash])
            if receipt:
                assert receipt["status"] == "0x1", receipt
                if int(rpc("eth_blockNumber", []), 16) >= int(receipt["blockNumber"], 16) + 1:
                    block = rpc("eth_getBlockByNumber", [receipt["blockNumber"], False])
                    assert block["hash"] == receipt["blockHash"]
                    report["transactions"].append(
                        {
                            "action": action,
                            "txHash": tx_hash,
                            "blockNumber": int(receipt["blockNumber"], 16),
                            "blockHash": receipt["blockHash"],
                        }
                    )
                    return receipt
            time.sleep(0.1)
        raise AssertionError("Local transaction did not confirm in time")

    people, _, project = setup_team(api)
    lead, _, _, client, resolver = people
    by_wallet = {p.wallet: p for p in people}
    contributors = sorted(p.wallet for p in people[:3])
    payees = [by_wallet[a] for a in contributors]
    for person in people:
        # Explicit Anvil-only synthetic gas allocation, never an Aevum faucet claim.
        rpc("anvil_setBalance", [person.wallet, hex(100 * 10**18)])
    transfer = (
        selector("transfer(address,uint256)")
        + encode(["address", "uint256"], [client.wallet, 300_000_000]).hex()
    )
    tx = rpc(
        "eth_sendTransaction",
        [
            {
                "from": deployment["deployer"],
                "to": deployment["token"],
                "data": transfer,
                "value": "0x0",
            }
        ],
    )
    mined(tx, "LOCAL_MOCK_TOKEN_TRANSFER_TO_CLIENT")

    def send(person, transaction, action):
        if person is None:
            tx_hash = rpc(
                "eth_sendTransaction",
                [
                    {
                        "from": deployment["deployer"],
                        "to": transaction["to"],
                        "data": transaction["data"],
                        "value": "0x0",
                    }
                ],
            )
        else:
            estimate = transaction.get("gasEstimate") or str(
                int(
                    rpc(
                        "eth_estimateGas",
                        [
                            {
                                "from": person.wallet,
                                "to": transaction["to"],
                                "data": transaction["data"],
                                "value": "0x0",
                            }
                        ],
                    ),
                    16,
                )
            )
            unsigned = {
                "chainId": 31337,
                "nonce": int(rpc("eth_getTransactionCount", [person.wallet, "pending"]), 16),
                "to": to_checksum_address(transaction["to"]),
                "data": transaction["data"],
                "value": 0,
                "gas": int(estimate) * 12 // 10 + 30000,
                "gasPrice": int(rpc("eth_gasPrice", []), 16),
            }
            signed = person.key.sign_transaction(unsigned)
            tx_hash = rpc("eth_sendRawTransaction", ["0x" + signed.raw_transaction.hex()])
        mined(tx_hash, action)
        return tx_hash

    def action(person, body):
        prepared = person.client.post(
            f"/api/v1/projects/{project['id']}/tx-intents",
            json=body,
            headers={"Origin": ORIGIN, "X-CSRF-Token": person.csrf, "Idempotency-Key": uuid4().hex},
        )
        assert prepared.status_code == 201, prepared.text
        intent = prepared.json()
        tx_hash = send(person, intent["transaction"], body["action"])
        confirmed = person.post(f"/tx-intents/{intent['id']}/broadcast", {"txHash": tx_hash})
        assert confirmed.status_code == 200 and confirmed.json()["status"] == "CONFIRMED", (
            confirmed.text
        )
        return tx_hash

    manifest = manifest_for(
        project, people, int(rpc("eth_getBlockByNumber", ["latest", False])["timestamp"], 16)
    )
    m1 = manifest["milestones"][0]
    m1["challengeSeconds"] = "5"
    m2 = copy.deepcopy(m1)
    m2.update(
        milestoneId="0x" + "02" * 32,
        title="Prospective second milestone",
        budget="120000000",
        reviewSeconds="120" if unanimous_acceptance else "1",
        challengeSeconds="5" if unanimous_acceptance else "15",
        resolutionSeconds="5",
    )
    for allocation, amount in zip(
        m2["allocations"], ["48000000", "42000000", "30000000"], strict=True
    ):
        allocation["amount"] = amount
    manifest["milestones"].append(m2)
    tasks = {}
    draft_ids = {}
    for m in manifest["milestones"]:
        response = lead.post(f"/projects/{project['id']}/milestones", {"milestone": m})
        assert response.status_code == 201, response.text
        draft_ids[m["milestoneId"]] = response.json()["id"]
        for p in payees:
            response = lead.post(
                f"/projects/{project['id']}/tasks",
                {
                    "milestoneId": m["milestoneId"],
                    "assigneeId": p.user["id"],
                    "title": "Synthetic deliverable",
                    "acceptanceCriteria": "Human review remains required",
                },
            )
            assert response.status_code == 201, response.text
            tasks[(m["milestoneId"], p.wallet)] = response.json()

    def activate(payload, base, proposal=None):
        body = {"baseVersion": str(base), "manifest": payload}
        if proposal:
            body["proposalId"] = proposal
        response = lead.post(f"/projects/{project['id']}/agreements/freeze", body)
        assert response.status_code == 201, response.text
        candidate = response.json()
        for p in people:
            response = p.post(
                f"/agreements/{candidate['id']}/signatures",
                {"signer": p.wallet, "signature": typed_signature(p, candidate["typedData"])},
            )
            assert response.status_code == 200, response.text
        built = lead.get(f"/agreements/{candidate['id']}/activation")
        assert built.status_code == 200, built.text
        tx_hash = send(None, built.json(), "ACTIVATE_V" + payload["version"])
        response = lead.post(f"/agreements/{candidate['id']}/confirm", {"txHash": tx_hash})
        assert response.status_code == 200 and response.json()["status"] == "confirmed", (
            response.text
        )
        return candidate

    one = activate(manifest, 0)
    action(client, {"action": "APPROVE_TOKEN", "milestoneId": m1["milestoneId"]})
    action(client, {"action": "FUND", "milestoneId": m1["milestoneId"]})
    bad = copy.deepcopy(manifest)
    bad["version"] = "2"
    bad["prevHash"] = one["manifestHash"]
    if unanimous_acceptance:
        bad["milestones"][0]["submissionDeadline"] = str(int(m1["submissionDeadline"]) + 3600)
    else:
        bad["milestones"][0]["scope"] = "Forbidden funded rewrite"
    assert (
        lead.post(
            f"/projects/{project['id']}/agreements/freeze", {"baseVersion": "1", "manifest": bad}
        ).status_code
        == 409
    )
    two_manifest = copy.deepcopy(manifest)
    two_manifest["version"] = "2"
    two_manifest["prevHash"] = one["manifestHash"]
    next_m2 = two_manifest["milestones"][1]
    if unanimous_acceptance:
        next_m2["submissionDeadline"] = str(int(m2["submissionDeadline"]) + 3600)
    else:
        next_m2["scope"] = "Safely revised unfunded work"
        for allocation, amount in zip(
            next_m2["allocations"], ["50000000", "40000000", "30000000"], strict=True
        ):
            allocation["amount"] = amount
    discussion = f"/projects/{project['id']}/intelligence"
    issue = client.post(discussion + "/issues", {"title": "Revise the unfunded milestone"})
    assert issue.status_code == 201, issue.text

    def comment(person, seq, message, link):
        response = person.post(
            discussion + "/discussion",
            {
                "expectedSequence": seq,
                "baseVersion": "1",
                "issueId": issue.json()["id"],
                "message": message,
                "link": link,
            },
        )
        assert response.status_code == 201, response.text

    comment(
        client,
        0,
        "Extend M2 by one hour only."
        if unanimous_acceptance
        else "Please revise the second milestone only.",
        {"kind": "MILESTONE", "targetId": draft_ids[m2["milestoneId"]]},
    )
    proposal = lead.post(
        f"/projects/{project['id']}/proposals",
        {
            "type": "MILESTONE",
            "baseVersion": "1",
            "changes": {"milestones": [next_m2]},
            "rationale": "Prospective amendment; funded M1 untouched",
        },
    )
    assert proposal.status_code == 201, proposal.text
    proposal = proposal.json()
    comment(
        lead,
        1,
        "Only the deadline changes."
        if unanimous_acceptance
        else "Redistribute M2 to 50, 40 and 30. M1 remains fixed.",
        {"kind": "PROPOSAL", "targetId": proposal["id"]},
    )
    assert client.get(discussion).json()["events"][1]["link"]["targetId"] == proposal["id"]
    if unanimous_acceptance:
        inbox = client.get("/inbox").json()["items"]
        assert (
            lead.post(
                "/inbox/read",
                {
                    "keys": [
                        row["event_key"]
                        for row in lead.get("/inbox").json()["items"]
                        if row["kind"] == "DISCUSSION"
                    ]
                },
            ).status_code
            == 200
        )
        assert any(row["kind"] == "DISCUSSION" for row in inbox)
    for p in payees[:2]:
        assert p.post(f"/proposals/{proposal['id']}/votes", {"vote": "YES"}).status_code == 200
    assert lead.get(f"/projects/{project['id']}").json()["activeVersion"] == "1"
    two = activate(two_manifest, 1, proposal["id"])
    if unanimous_acceptance:
        versions = client.get(f"/projects/{project['id']}/agreements").json()["items"]
        assert next(a for a in versions if a["version"] == "1")["manifest"] == manifest
        current = next(a for a in versions if a["status"] == "ACTIVE")
        assert current["manifest"] == two_manifest
        assert current["manifest"]["milestones"][0] == m1
        assert next_m2 == {**m2, "submissionDeadline": str(int(m2["submissionDeadline"]) + 3600)}
        assert (
            payees[0].post(f"/proposals/{proposal['id']}/votes", {"vote": "NO"}).status_code == 409
        )
    repeated_fund = client.client.post(
        f"/api/v1/projects/{project['id']}/tx-intents",
        json={"action": "FUND", "milestoneId": m1["milestoneId"]},
        headers={"Origin": ORIGIN, "X-CSRF-Token": client.csrf, "Idempotency-Key": uuid4().hex},
    )
    assert repeated_fund.status_code == 409
    before = lead.get(f"/projects/{project['id']}/settlement")
    assert before.status_code == 200, before.text
    assert before.json()["milestones"][0]["version"] == "1"
    action(client, {"action": "APPROVE_TOKEN", "milestoneId": m2["milestoneId"]})
    action(client, {"action": "FUND", "milestoneId": m2["milestoneId"]})
    oauth(lead, 100, project)
    connection = lead.get(f"/projects/{project['id']}/integrations/github").json()
    connection = connection[0] if isinstance(connection, list) else connection["items"][0]
    batches = {}
    records = {}
    for m in two_manifest["milestones"]:
        for p in payees:
            task = tasks[(m["milestoneId"], p.wallet)]
            if p is lead and m["milestoneId"] == m1["milestoneId"]:
                response = p.post(
                    f"/projects/{project['id']}/evidence/import",
                    {
                        "integrationId": connection["id"],
                        "pullNumber": 7,
                        "taskId": task["id"],
                        "summary": "Explicit synthetic GitHub HTTP fixture",
                    },
                )
            else:
                response = p.client.post(
                    f"/api/v1/projects/{project['id']}/evidence/upload",
                    data={"taskId": task["id"], "summary": "Synthetic local deliverable"},
                    files={
                        "file": (
                            "demo.txt",
                            b"Synthetic testnet deliverable, no customer bytes.",
                            "text/plain",
                        )
                    },
                    headers={
                        "Origin": ORIGIN,
                        "X-CSRF-Token": p.csrf,
                        "Idempotency-Key": uuid4().hex,
                    },
                )
            assert response.status_code == 201, response.text
            record = response.json()
            records[(m["milestoneId"], p.wallet)] = record
            response = p.post(
                f"/projects/{project['id']}/evidence/batches", {"recordIds": [record["id"]]}
            )
            assert response.status_code == 201, response.text
            batches[(m["milestoneId"], p.wallet)] = response.json()

    def anchor_submit(p, mid):
        batch = batches[(mid, p.wallet)]
        action(p, {"action": "ANCHOR", "batchId": batch["id"]})
        action(p, {"action": "SUBMIT", "milestoneId": mid, "root": batch["root"]})

    if unanimous_acceptance:
        # Independent clean path. Every client acceptance follows proof readback.
        for m in two_manifest["milestones"]:
            mid = m["milestoneId"]
            for p in payees:
                task = tasks[(mid, p.wallet)]
                progress = p.client.patch(
                    "/api/v1/tasks/" + task["id"],
                    json={"expectedRevision": task["revision"], "status": "SUBMITTED"},
                    headers={"Origin": ORIGIN, "X-CSRF-Token": p.csrf},
                )
                assert progress.status_code == 200 and not progress.json()["financialAcceptance"]
                anchor_submit(p, mid)
                record, batch = records[mid, p.wallet], batches[mid, p.wallet]
                proof = client.get(f"/evidence/{record['id']}/proof?batchId={batch['id']}")
                assert proof.status_code == 200, proof.text
                assert proof.json()["root"] == batch["root"]
                action(client, {"action": "ACCEPT", "milestoneId": mid, "payee": p.wallet})
        # Wait for the signed challenge period on the isolated development chain.
        rpc("evm_increaseTime", [6])
        rpc("evm_mine", [])
        rpc("evm_mine", [])
        for m in two_manifest["milestones"]:
            for p in payees:
                action(
                    lead, {"action": "CLAIM", "milestoneId": m["milestoneId"], "payee": p.wallet}
                )
        ledger = client.get(f"/projects/{project['id']}/settlement").json()
        assert ledger["summary"] == {
            "budget": "300000000",
            "outstanding": "0",
            "paid": "300000000",
            "refunded": "0",
        }
        assert ledger["globalTokenBalance"] == ledger["globalOutstanding"] == "0"
        assert len(ledger["milestones"]) == 2
        for m in ledger["milestones"]:
            assert len(m["tranches"]) == 3
            assert all(t["state"] == "SETTLED" for t in m["tranches"])
        for person, expected in zip(
            [*payees, client], [120000000, 105000000, 75000000, 0], strict=True
        ):
            assert (
                api.state.registry.call(
                    deployment["token"],
                    "balanceOf(address)",
                    ["address"],
                    [person.wallet],
                    ["uint256"],
                )[0]
                == expected
            )
        feed = client.get(f"/projects/{project['id']}/activity?kind=CHAIN&limit=100").json()
        assert len([e for e in feed["items"] if e["headline"] == "TrancheSettled"]) == 6
        if os.getenv("GF_TEST_PG_CONTAINER"):
            from recovery_drill import verify_recovery

            verify_recovery(api)
        http.close()
        return

    for p in payees:
        anchor_submit(p, m1["milestoneId"])
    for p in [payees[0], payees[2]]:
        action(client, {"action": "ACCEPT", "milestoneId": m1["milestoneId"], "payee": p.wallet})
    reason = client.post(
        f"/projects/{project['id']}/disputes/draft",
        {
            "milestoneId": m1["milestoneId"],
            "payee": payees[1].wallet,
            "rationale": "Synthetic disputed tranche only",
            "evidenceIds": [records[(m1["milestoneId"], payees[1].wallet)]["id"]],
        },
    )
    assert reason.status_code == 201, reason.text
    action(
        client,
        {
            "action": "DISPUTE",
            "milestoneId": m1["milestoneId"],
            "payee": payees[1].wallet,
            "reasonHash": reason.json()["hash"],
        },
    )
    for p in [payees[0], payees[2]]:
        action(lead, {"action": "CLAIM", "milestoneId": m1["milestoneId"], "payee": p.wallet})
    partial = lead.get(f"/projects/{project['id']}/settlement").json()
    m1state = next(m for m in partial["milestones"] if m["milestoneId"] == m1["milestoneId"])
    assert [t["state"] for t in m1state["tranches"]] == ["SETTLED", "DISPUTED", "SETTLED"]
    for p, body, expected in [
        (
            lead,
            {"action": "CLAIM", "milestoneId": m1["milestoneId"], "payee": payees[1].wallet},
            409,
        ),
        (
            resolver,
            {
                "action": "RESOLVE",
                "milestoneId": m1["milestoneId"],
                "payee": payees[1].wallet,
                "awardPayeeUnits": "63000001",
                "decisionHash": "0x" + "ad" * 32,
            },
            409,
        ),
        (
            lead,
            {
                "action": "RESOLVE",
                "milestoneId": m1["milestoneId"],
                "payee": payees[1].wallet,
                "awardPayeeUnits": "40000000",
                "decisionHash": "0x" + "ad" * 32,
            },
            403,
        ),
    ]:
        rejected = p.client.post(
            f"/api/v1/projects/{project['id']}/tx-intents",
            json=body,
            headers={"Origin": ORIGIN, "X-CSRF-Token": p.csrf, "Idempotency-Key": uuid4().hex},
        )
        assert rejected.status_code == expected, rejected.text
    decision = resolver.post(
        f"/disputes/{reason.json()['id']}/decision-draft",
        {
            "milestoneId": m1["milestoneId"],
            "payee": payees[1].wallet,
            "awardPayeeUnits": "40000000",
            "rationale": "Synthetic bounded award",
            "evidenceIds": [],
        },
    )
    assert decision.status_code == 201, decision.text
    action(
        resolver,
        {
            "action": "RESOLVE",
            "milestoneId": m1["milestoneId"],
            "payee": payees[1].wallet,
            "awardPayeeUnits": "40000000",
            "decisionHash": decision.json()["hash"],
        },
    )
    action(lead, {"action": "CLAIM", "milestoneId": m1["milestoneId"], "payee": payees[1].wallet})
    # M2 exercises the signed resolver timeout and deterministic deemed-acceptance path.
    anchor_submit(payees[1], m2["milestoneId"])
    action(
        payees[1],
        {
            "action": "DISPUTE",
            "milestoneId": m2["milestoneId"],
            "payee": payees[1].wallet,
            "reasonHash": "0x" + "ac" * 32,
        },
    )
    for p in [payees[0], payees[2]]:
        anchor_submit(p, m2["milestoneId"])
    for p in [payees[1], payees[0], payees[2]]:
        action(lead, {"action": "TIMEOUT", "milestoneId": m2["milestoneId"], "payee": p.wallet})
    for p in payees:
        action(lead, {"action": "CLAIM", "milestoneId": m2["milestoneId"], "payee": p.wallet})
    final = lead.get(f"/projects/{project['id']}/settlement")
    assert final.status_code == 200, final.text
    final = final.json()
    assert final["summary"] == {
        "budget": "300000000",
        "outstanding": "0",
        "paid": "257000000",
        "refunded": "43000000",
    }
    assert final["globalTokenBalance"] == "0" and final["globalOutstanding"] == "0"
    for m in final["milestones"]:
        assert sum(int(t["paid"]) + int(t["refunded"]) for t in m["tranches"]) == int(m["budget"])
        assert all(t["state"] in {"SETTLED", "REFUNDED"} for t in m["tranches"])
    balances = {
        p.wallet: str(
            api.state.registry.call(
                deployment["token"], "balanceOf(address)", ["address"], [p.wallet], ["uint256"]
            )[0]
        )
        for p in people
    }
    assert [balances[p.wallet] for p in payees] == ["122000000", "60000000", "75000000"]
    assert balances[client.wallet] == "43000000"
    duplicate = lead.client.post(
        f"/api/v1/projects/{project['id']}/tx-intents",
        json={"action": "CLAIM", "milestoneId": m1["milestoneId"], "payee": payees[1].wallet},
        headers={"Origin": ORIGIN, "X-CSRF-Token": lead.csrf, "Idempotency-Key": uuid4().hex},
    )
    assert duplicate.status_code == 409
    proof_record = records[(m1["milestoneId"], lead.wallet)]
    proof_batch = batches[(m1["milestoneId"], lead.wallet)]
    proof = lead.get(f"/evidence/{proof_record['id']}/proof?batchId={proof_batch['id']}")
    assert proof.status_code == 200, proof.text
    proof_path = root / "docs/testing/payment-proof-anvil.json"
    proof_path.write_text(
        json.dumps(proof.json(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    verified = subprocess.run(
        [
            "node",
            "scripts/verify-evidence.mjs",
            "--file",
            str(proof_path),
            "--rpc",
            CHAIN_RPC_URL,
            "--registry",
            deployment["evidence"],
            "--registry-code-hash",
            deployment["evidenceCodeHash"],
            "--chain-id",
            "31337",
        ],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert verified.returncode == 0, verified.stderr
    report.update(
        status="PASS",
        projectId=project["chainProjectId"],
        summary=final["summary"],
        balances=balances,
        signers=5,
        smtpMessages=api.state.mailer.delivered,
        independentVerifier=json.loads(verified.stdout),
        safetyChecks={
            "fundedRewriteRejected": True,
            "partialDisputeOnly": True,
            "doublePayoutRejected": True,
            "fundedV1UnaffectedByV2": True,
            "resolverBounded": True,
            "deemedAcceptance": True,
            "fallbackConserved": True,
        },
        agreementVersions=[
            {"version": "1", "manifestHash": one["manifestHash"]},
            {"version": "2", "manifestHash": two["manifestHash"], "prevHash": one["manifestHash"]},
        ],
        note="Actual local signed transactions/receipts and mock ERC20 balances only. "
        "No Aevum transaction or live GitHub provenance.",
    )
    from uuid import UUID

    from sqlalchemy import select
    from sqlalchemy.orm import Session

    from app.projects.models import Project
    from app.reconciliation.service import sync_project
    from app.settlement.models import ChainEvent

    with Session(api.state.engine) as db, db.begin():
        indexed = sync_project(db, db.get(Project, UUID(project["id"])), api.state.registry, 5000)
        assert indexed.status == "CURRENT" and indexed.missing_manifests == []
        observations = db.scalars(
            select(ChainEvent).where(ChainEvent.project_id == UUID(project["id"]))
        ).all()
        assert any(e.event_name == "AgreementActivated" for e in observations)
        assert any(e.event_name == "TrancheSettled" for e in observations)
        report["canonicalIndexer"] = {
            "status": indexed.status,
            "eventCount": len(observations),
            "confirmedThrough": indexed.checkpoint_height,
        }
    (root / "docs/testing/protected-payment-e2e.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    http.close()
