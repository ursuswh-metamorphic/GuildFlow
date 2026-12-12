"""Scripted synthetic HTTP/SMTP/Anvil demo, never public chain or human acceptance."""

import json
import os
import re
import time
from contextlib import ExitStack
from pathlib import Path
from uuid import uuid4

import httpx
from eth_abi import encode

from app.agreements.chain import selector

ORIGIN = os.environ.get("GUILDFLOW_ALLOWED_ORIGIN", "http://localhost:3100")
RPC = "http://anvil:8545"
API = "http://api:8000/api/v1"
MAIL = "http://mailpit:8025"
REPORT = Path("/release/demo.json")


def rpc(method, params):
    result = httpx.post(
        RPC, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, timeout=30
    ).json()
    if "error" in result:
        raise RuntimeError("LOCAL_ANVIL_RPC_FAILED_" + method)
    return result["result"]


def call(client, method, route, body=None):
    response = client.request(
        method,
        route,
        json=body,
        headers={"Idempotency-Key": str(uuid4())} if method != "GET" else None,
    )
    if not response.is_success:
        raise RuntimeError(
            f"DEMO_API_{response.status_code}_{response.json().get('code', 'FAILED')}_{route}"
        )
    return response.json()


def inbox_token(email, subject):
    for _ in range(30):
        messages = httpx.get(MAIL + "/api/v1/messages").json()["messages"]
        for row in messages:
            if row["Subject"] == subject and any(a["Address"] == email for a in row["To"]):
                message = httpx.get(MAIL + "/api/v1/message/" + row["ID"]).json()
                found = re.search(
                    r"\n\n([A-Za-z0-9_-]{43})\n\n", message["Text"].replace("\r\n", "\n")
                )
                if found:
                    return found.group(1)
        time.sleep(0.2)
    raise RuntimeError("DEMO_SMTP_UNAVAILABLE")


def main():
    if os.environ.get("GUILDFLOW_RELEASE_DEMO") != "true" or rpc("eth_chainId", []) != "0x7a69":
        raise SystemExit("Local release demo on Anvil 31337 only")
    if REPORT.exists():
        print(
            json.dumps(
                {
                    "status": "EXISTING_DEMO",
                    "projectId": json.loads(REPORT.read_text())["projectId"],
                }
            )
        )
        return
    marker = Path("/release/demo-started.json")
    with marker.open("x") as output:
        output.write('{"status":"STARTED"}')
    # Interrupted initialization must be inspected, never silently duplicated.
    transactions = []

    def send(sender, transaction, action):
        assert rpc("eth_chainId", []) == "0x7a69"
        tx = rpc(
            "eth_sendTransaction",
            [
                {
                    "from": sender,
                    "to": transaction["to"],
                    "data": transaction["data"],
                    "value": "0x0",
                    "gas": "0x7a1200",
                }
            ],
        )
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            receipt = rpc("eth_getTransactionReceipt", [tx])
            if receipt:
                if receipt["status"] != "0x1":
                    raise RuntimeError("LOCAL_DEMO_TRANSACTION_FAILED")
                if int(rpc("eth_blockNumber", []), 16) >= int(receipt["blockNumber"], 16) + 1:
                    break
            time.sleep(0.2)
        else:
            raise RuntimeError("LOCAL_DEMO_CONFIRMATION_TIMEOUT")
        transactions.append({"action": action, "txHash": tx, "blockNumber": receipt["blockNumber"]})
        print(json.dumps({"localConfirmedAction": action, "txHash": tx}), flush=True)
        return tx

    with ExitStack() as stack:
        accounts = rpc("eth_accounts", [])[:5]
        emails = [
            "demo-lead@example.com",
            "demo-contributor-2@example.com",
            "demo-contributor-3@example.com",
            "demo-client@example.com",
            "demo-resolver@example.com",
        ]
        people = []
        for address, email in zip(accounts, emails, strict=True):
            client = stack.enter_context(
                httpx.Client(base_url=API, headers={"Origin": ORIGIN}, timeout=60)
            )
            call(client, "POST", "/auth/login-request", {"email": email})
            identity = call(
                client,
                "POST",
                "/auth/login-verify",
                {"token": inbox_token(email, "GuildFlow sign-in code")},
            )
            client.headers["X-CSRF-Token"] = identity["csrfToken"]
            challenge = call(
                client, "POST", "/wallets/challenge", {"chainId": 31337, "address": address}
            )
            signature = rpc("eth_sign", [address, "0x" + challenge["message"].encode().hex()])
            call(
                client,
                "POST",
                "/wallets/verify",
                {
                    "challengeId": challenge["id"],
                    "message": challenge["message"],
                    "signature": signature,
                },
            )
            people.append(
                {
                    "http": client,
                    "wallet": address.lower(),
                    "email": email,
                    "user": identity["user"],
                }
            )
        lead, second, third, client, resolver = people
        guild = call(lead["http"], "POST", "/guilds", {"name": "Synthetic release collective"})
        project = call(
            lead["http"],
            "POST",
            f"/guilds/{guild['id']}/projects",
            {
                "name": "Synthetic Docker protected settlement",
                "chainId": 31337,
                "leadWalletAddress": lead["wallet"],
            },
        )
        prefix = f"/projects/{project['id']}"
        for person, role in [
            (second, "CONTRIBUTOR"),
            (third, "CONTRIBUTOR"),
            (client, "CLIENT"),
            (resolver, "RESOLVER"),
        ]:
            call(
                lead["http"],
                "POST",
                f"/guilds/{guild['id']}/invites",
                {"email": person["email"], "role": role, "projectId": project["id"]},
            )
            call(
                person["http"],
                "POST",
                "/invites/accept",
                {
                    "token": inbox_token(person["email"], "GuildFlow workspace invitation"),
                    "walletAddress": person["wallet"],
                },
            )
        project = call(lead["http"], "GET", prefix)
        now = int(rpc("eth_getBlockByNumber", ["latest", False])["timestamp"], 16)
        contributors = sorted(p["wallet"] for p in people[:3])
        milestone = {
            "milestoneId": "0x" + "01" * 32,
            "title": "Two mock USD local delivery",
            "scope": (
                "REST API, evidence proof and protected settlement. "
                "No mobile onboarding or calendar."
            ),
            "acceptanceCriteria": "Three synthetic text reports; human review required.",
            "token": project["token"],
            "budget": "2000000",
            "submissionDeadline": str(now + 7 * 86400),
            "reviewSeconds": "3600",
            "challengeSeconds": "60",
            "resolutionSeconds": "3600",
            "allocations": [
                {"payee": wallet, "amount": amount, "fallbackPayeeBps": "5000"}
                for wallet, amount in zip(contributors, ["800000", "500000", "700000"], strict=True)
            ],
        }
        manifest = {
            "schemaVersion": "1",
            "chainId": "31337",
            "registry": project["registry"],
            "escrow": project["escrow"],
            "projectId": project["chainProjectId"],
            "version": "1",
            "prevHash": "0x" + "00" * 32,
            "client": client["wallet"],
            "contributors": contributors,
            "resolver": resolver["wallet"],
            "title": project["name"],
            "scope": milestone["scope"],
            "acceptanceCriteria": milestone["acceptanceCriteria"],
            "signDeadline": str(now + 3600),
            "milestones": [milestone],
        }
        call(lead["http"], "POST", prefix + "/milestones", {"milestone": milestone})
        tasks = {}
        for person in people[:3]:
            tasks[person["wallet"]] = call(
                lead["http"],
                "POST",
                prefix + "/tasks",
                {
                    "milestoneId": milestone["milestoneId"],
                    "assigneeId": person["user"]["id"],
                    "title": "Synthetic evidence report",
                    "acceptanceCriteria": "Review inert local report; no source authorship claim.",
                },
            )
        candidate = call(
            lead["http"],
            "POST",
            prefix + "/agreements/freeze",
            {"baseVersion": "0", "manifest": manifest},
        )
        for person in people:
            signature = rpc(
                "eth_signTypedData_v4", [person["wallet"], json.dumps(candidate["typedData"])]
            )
            call(
                person["http"],
                "POST",
                f"/agreements/{candidate['id']}/signatures",
                {"signer": person["wallet"], "signature": signature},
            )
        prepared = call(lead["http"], "GET", f"/agreements/{candidate['id']}/activation")
        tx = send(lead["wallet"], prepared, "ACTIVATE_LOCAL_V1")
        confirmed = call(
            lead["http"], "POST", f"/agreements/{candidate['id']}/confirm", {"txHash": tx}
        )
        assert confirmed["status"] == "confirmed"

        def action(person, body):
            intent = call(person["http"], "POST", prefix + "/tx-intents", body)
            tx = send(person["wallet"], intent["transaction"], body["action"])
            result = call(
                person["http"], "POST", f"/tx-intents/{intent['id']}/broadcast", {"txHash": tx}
            )
            assert result["status"] == "CONFIRMED"

        send(
            lead["wallet"],
            {
                "to": project["token"],
                "data": selector("transfer(address,uint256)")
                + encode(["address", "uint256"], [client["wallet"], 2000000]).hex(),
            },
            "TRANSFER_MOCK_TOKEN",
        )
        for name in ["APPROVE_TOKEN", "FUND"]:
            action(client, {"action": name, "milestoneId": milestone["milestoneId"]})
        records = {}
        for person in people[:3]:
            response = person["http"].post(
                prefix + "/evidence/upload",
                headers={"Idempotency-Key": str(uuid4())},
                data={
                    "taskId": tasks[person["wallet"]]["id"],
                    "summary": "Scripted synthetic local evidence; not GitHub source verified",
                },
                files={
                    "file": (
                        "demo.txt",
                        b"Synthetic local report. No customer bytes.",
                        "text/plain",
                    )
                },
            )
            if response.status_code != 201:
                raise RuntimeError(
                    f"DEMO_UPLOAD_{response.status_code}_{response.json().get('code', 'FAILED')}"
                )
            record = response.json()
            records[person["wallet"]] = record
            batch = call(
                person["http"], "POST", prefix + "/evidence/batches", {"recordIds": [record["id"]]}
            )
            action(person, {"action": "ANCHOR", "batchId": batch["id"]})
            action(
                person,
                {
                    "action": "SUBMIT",
                    "milestoneId": milestone["milestoneId"],
                    "root": batch["root"],
                },
            )
        disputed = contributors[0]
        for wallet in contributors[1:]:
            action(
                client,
                {"action": "ACCEPT", "milestoneId": milestone["milestoneId"], "payee": wallet},
            )
        reason = call(
            client["http"],
            "POST",
            prefix + "/disputes/draft",
            {
                "milestoneId": milestone["milestoneId"],
                "payee": disputed,
                "rationale": "Scripted local partial dispute, not an actual participant position",
                "evidenceIds": [records[disputed]["id"]],
            },
        )
        action(
            client,
            {
                "action": "DISPUTE",
                "milestoneId": milestone["milestoneId"],
                "payee": disputed,
                "reasonHash": reason["hash"],
            },
        )
        decision = call(
            resolver["http"],
            "POST",
            f"/disputes/{reason['id']}/decision-draft",
            {
                "milestoneId": milestone["milestoneId"],
                "payee": disputed,
                "awardPayeeUnits": "400000",
                "rationale": "Scripted local bounded half award",
            },
        )
        action(
            resolver,
            {
                "action": "RESOLVE",
                "milestoneId": milestone["milestoneId"],
                "payee": disputed,
                "awardPayeeUnits": "400000",
                "decisionHash": decision["hash"],
            },
        )
        current = call(lead["http"], "GET", prefix + "/settlement")["milestones"][0]
        claim_deadline = max(
            int(t["acceptedAt"]) + int(current["challengeSeconds"])
            for t in current["tranches"]
            if t["state"] == "ACCEPTED"
        )
        # Wait real block time; do not bypass RPC freshness through future timestamps.
        wait_until = time.monotonic() + 125
        while (
            int(rpc("eth_getBlockByNumber", ["latest", False])["timestamp"], 16)
            < claim_deadline + 4
        ):
            if time.monotonic() > wait_until:
                raise RuntimeError("LOCAL_CHALLENGE_WINDOW_TIMEOUT")
            time.sleep(1)
        for wallet in contributors:
            action(
                lead, {"action": "CLAIM", "milestoneId": milestone["milestoneId"], "payee": wallet}
            )
        settlement = call(lead["http"], "GET", prefix + "/settlement")
        assert settlement["summary"] == {
            "budget": "2000000",
            "outstanding": "0",
            "paid": "1600000",
            "refunded": "400000",
        }
        issue = call(
            client["http"],
            "POST",
            prefix + "/intelligence/issues",
            {"title": "Synthetic prospective mobile and calendar scope change"},
        )
        overview = call(client["http"], "GET", prefix + "/intelligence")
        call(
            client["http"],
            "POST",
            prefix + "/intelligence/discussion",
            {
                "issueId": issue["id"],
                "expectedSequence": overview["nextSequence"],
                "baseVersion": "1",
                "message": (
                    "Synthetic scripted client request: add mobile onboarding and a calendar "
                    "as new unfunded work. Estimates and participant consent remain unknown."
                ),
            },
        )
        report = {
            "kind": "SCRIPTED_SYNTHETIC_DOCKER_DEMO_NOT_HUMAN_ACCEPTANCE",
            "status": "PASSED",
            "chainId": 31337,
            "projectId": project["id"],
            "agreementId": candidate["id"],
            "issueId": issue["id"],
            "emails": emails,
            "transactions": transactions,
            "summary": settlement["summary"],
            "actualLlmCalls": 0,
            "publicChainTransactions": 0,
            "githubSourceVerified": False,
        }
        REPORT.write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report))
        for person in people:
            call(person["http"], "POST", "/auth/logout")


if __name__ == "__main__":
    main()
