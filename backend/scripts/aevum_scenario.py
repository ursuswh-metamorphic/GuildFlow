"""Fixed 2-token, three-payee HTTP/API scenario for the owner-console operator."""

import json
import re
import time
from uuid import uuid4

import httpx
from eth_abi import encode
from eth_account.messages import encode_defunct, encode_typed_data
from eth_hash.auto import keccak

from app.agreements.chain import activation_data, selector
from app.agreements.manifest import AgreementManifest, commitments
from scripts.aevum_operator import ROOT, ContractReverted, require

LEAD = "contributor-1-lead"
SECOND = "contributor-2"
THIRD = "contributor-3"
PARTIES = [LEAD, SECOND, THIRD, "client", "resolver"]
MID = "0x" + "01" * 32


def encoded_action(run, project_id, role, body, calculated, batches):
    """Rebuild exact authorized calldata independently of the API transaction response."""
    pid, mid = bytes.fromhex(project_id[2:]), bytes.fromhex(MID[2:])
    escrow = run.report["deployment"]["MilestoneEscrow"]["address"]
    action = body["action"]
    require(body.get("milestoneId", MID) == MID, "UNREVIEWED_MILESTONE")
    if action == "APPROVE_TOKEN":
        return run.token, selector("approve(address,uint256)") + encode(
            ["address", "uint256"], [escrow, 2_000_000]
        ).hex()
    if action == "FUND":
        from app.agreements.manifest import TERMS_TYPES

        term = calculated["terms"][0]
        wire = term["values"]
        values = [
            pid,
            int(wire[1]),
            mid,
            wire[3],
            *[int(wire[i]) for i in range(4, 9)],
            wire[9],
            list(map(int, wire[10])),
            list(map(int, wire[11])),
        ]
        signature = "fund((" + ",".join(TERMS_TYPES) + "),bytes32[])"
        return escrow, selector(signature) + encode(
            ["(" + ",".join(TERMS_TYPES) + ")", "bytes32[]"],
            [values, [bytes.fromhex(p[2:]) for p in term["proof"]]],
        ).hex()
    if action == "ANCHOR":
        require(body["batchId"] == batches[role]["id"], "UNREVIEWED_BATCH")
        return run.report["deployment"]["EvidenceRegistry"]["address"], (
            selector("anchor(bytes32,bytes32,address,bytes32)")
            + encode(
                ["bytes32", "bytes32", "address", "bytes32"],
                [pid, mid, run.addresses[role], bytes.fromhex(batches[role]["root"][2:])],
            ).hex()
        )
    if action == "SUBMIT":
        require(body["root"] == batches[role]["root"], "UNREVIEWED_SUBMISSION_ROOT")
        return escrow, selector("submit(bytes32,bytes32,bytes32)") + encode(
            ["bytes32"] * 3, [pid, mid, bytes.fromhex(body["root"][2:])]
        ).hex()
    payee = body["payee"]
    require(payee in [run.addresses[r] for r in [LEAD, SECOND, THIRD]], "UNREVIEWED_PAYEE")
    types, values = ["bytes32", "bytes32", "address"], [pid, mid, payee]
    if action in {"ACCEPT", "CLAIM"}:
        signature = action.lower() + "(bytes32,bytes32,address)"
    elif action == "DISPUTE":
        signature = "openDispute(bytes32,bytes32,address,bytes32)"
        types += ["bytes32"]
        values += [bytes.fromhex(body["reasonHash"][2:])]
    elif action == "RESOLVE":
        require(
            body["awardPayeeUnits"] == "300000" and payee == run.addresses[SECOND],
            "UNREVIEWED_AWARD",
        )
        signature = "resolve(bytes32,bytes32,address,uint256,bytes32)"
        types += ["uint256", "bytes32"]
        values += [300_000, bytes.fromhex(body["decisionHash"][2:])]
    else:
        raise RuntimeError("UNREVIEWED_ACTION")
    return escrow, selector(signature) + encode(types, values).hex()


class Person:
    def __init__(self, run, role):
        self.run, self.role = run, role
        self.wallet = run.addresses[role]
        self.email = f"aevum-{role}-{run.report['runId']}@example.com"
        self.http = httpx.Client(
            base_url="http://localhost:8000/api/v1",
            timeout=45,
            headers={"Origin": "http://localhost:3000"},
            follow_redirects=False,
        )
        self.post("/auth/login-request", {"email": self.email})
        session = self.post("/auth/login-verify", {"token": self.mail_token()})
        self.user = session["user"]
        self.http.headers["X-CSRF-Token"] = session["csrfToken"]
        me = self.get("/me")
        if not any(
            w["address"] == self.wallet and w["chainId"] == run.chain_id for w in me["wallets"]
        ):
            challenge = self.post(
                "/wallets/challenge", {"chainId": run.chain_id, "address": self.wallet}
            )
            signed = run.accounts[role].sign_message(encode_defunct(text=challenge["message"]))
            self.post(
                "/wallets/verify",
                {
                    "challengeId": challenge["id"],
                    "message": challenge["message"],
                    "signature": "0x" + bytes(signed.signature).hex(),
                },
            )

    def mail_token(self):
        for _ in range(30):
            messages = self.run.http.get("http://127.0.0.1:18025/api/v1/messages").json()[
                "messages"
            ]
            for message in messages:
                if any(a["Address"].casefold() == self.email for a in message["To"]):
                    detail = self.run.http.get(
                        "http://127.0.0.1:18025/api/v1/message/" + message["ID"]
                    ).json()
                    token = re.search(
                        r"\n\n([A-Za-z0-9_-]{43})\n\n", detail["Text"].replace("\r\n", "\n")
                    )
                    if token:
                        return token.group(1)
            time.sleep(0.3)
        raise RuntimeError("LOCAL_SYNTHETIC_SMTP_MESSAGE_MISSING")

    def request(self, method, path, body=None, **kwargs):
        response = self.http.request(method, path, json=body, **kwargs)
        if response.status_code not in {200, 201, 202}:
            raise RuntimeError("API_" + str(response.status_code) + "_" + path.split("?")[0])
        return response.json()

    def post(self, path, body=None, **kwargs):
        return self.request("POST", path, body, **kwargs)

    def get(self, path):
        return self.request("GET", path)


def checked_transaction(run, project_id, role, body, calculated, batches, tx):
    require(
        tx["chainId"] == run.chain_id
        and tx["expectedFrom"] == run.addresses[role]
        and tx["value"] == "0",
        "INTENT_SCOPE_MISMATCH",
    )
    expected_to, expected_data = encoded_action(run, project_id, role, body, calculated, batches)
    require(
        tx["to"] == expected_to and tx["data"] == expected_data, "INDEPENDENT_CALLDATA_MISMATCH"
    )


def balances(run):
    block = run.rpc("eth_getBlockByNumber", ["latest", False])
    result = {
        role: str(
            run.call(run.token, "balanceOf(address)", ["address"], [address], tag=block["number"])[
                0
            ]
        )
        for role, address in run.addresses.items()
    }
    require(
        run.rpc("eth_getBlockByNumber", [block["number"], False])["hash"] == block["hash"],
        "BALANCE_SNAPSHOT_REORGED",
    )
    run.report.setdefault("balanceSnapshots", []).append(
        {"blockNumber": block["number"], "blockHash": block["hash"], "balances": result}
    )
    return result


def scenario(run):
    people = {role: Person(run, role) for role in PARTIES}
    try:
        lead, client, resolver = people[LEAD], people["client"], people["resolver"]
        guild = run.once("guild", lambda: lead.post("/guilds", {"name": "GuildFlow Aevum smoke"}))
        project = run.once(
            "project",
            lambda: lead.post(
                f"/guilds/{guild['id']}/projects",
                {
                    "name": "Aevum protected settlement " + run.report["runId"],
                    "chainId": run.chain_id,
                    "leadWalletAddress": lead.wallet,
                },
            ),
        )
        pid = project["id"]
        for role in PARTIES[1:]:
            person = people[role]
            key = "joined_" + role
            if key not in run.report["steps"]:
                lead.post(
                    f"/guilds/{guild['id']}/invites",
                    {
                        "email": person.email,
                        "role": "CLIENT"
                        if role == "client"
                        else "RESOLVER"
                        if role == "resolver"
                        else "CONTRIBUTOR",
                        "projectId": pid,
                    },
                )
                joined = person.post(
                    "/invites/accept",
                    {"token": person.mail_token(), "walletAddress": person.wallet},
                )
                run.report["steps"][key] = {"accepted": bool(joined)}
                run.save()
        project = lead.get("/projects/" + pid)
        run.report["projectId"] = pid
        run.report["chainProjectId"] = project["chainProjectId"]
        d = run.report["deployment"]

        def manifest():
            now = int(run.rpc("eth_getBlockByNumber", ["latest", False])["timestamp"], 16)
            allocations = [
                {"payee": people[r].wallet, "amount": amount, "fallbackPayeeBps": "5000"}
                for r, amount in [(LEAD, "800000"), (SECOND, "700000"), (THIRD, "500000")]
            ]
            return {
                "schemaVersion": "1",
                "chainId": str(run.chain_id),
                "registry": d["AgreementRegistry"]["address"],
                "escrow": d["MilestoneEscrow"]["address"],
                "projectId": project["chainProjectId"],
                "version": "1",
                "prevHash": "0x" + "00" * 32,
                "client": client.wallet,
                "contributors": sorted(people[r].wallet for r in [LEAD, SECOND, THIRD]),
                "resolver": resolver.wallet,
                "title": project["name"],
                "scope": "Synthetic testnet deliverable. Owner controls all role wallets.",
                "acceptanceCriteria": "Verify scoped evidence and protected partial settlement.",
                "signDeadline": str(now + 7200),
                "milestones": [
                    {
                        "milestoneId": MID,
                        "title": "Two tUSD8 smoke delivery",
                        "scope": "Three synthetic reports.",
                        "acceptanceCriteria": "Two accepted shares; one partial dispute.",
                        "token": run.token,
                        "budget": "2000000",
                        "submissionDeadline": str(now + 86400),
                        "reviewSeconds": "3600",
                        "challengeSeconds": "60",
                        "resolutionSeconds": "3600",
                        "allocations": sorted(allocations, key=lambda a: a["payee"]),
                    }
                ],
            }

        reviewed = run.once("reviewedManifest", manifest)
        milestone = reviewed["milestones"][0]
        run.once(
            "milestone", lambda: lead.post(f"/projects/{pid}/milestones", {"milestone": milestone})
        )
        candidate = run.once(
            "candidate",
            lambda: lead.post(
                f"/projects/{pid}/agreements/freeze",
                {
                    "baseVersion": "0",
                    "manifest": reviewed,
                },
            ),
        )
        calculated = commitments(AgreementManifest.model_validate(reviewed))
        require(
            all(
                calculated[k] == candidate[k]
                for k in ["manifestHash", "termsRoot", "partiesHash", "typedData"]
            ),
            "INDEPENDENT_AGREEMENT_COMMITMENT_MISMATCH",
        )
        for role in PARTIES:

            def sign(r=role):
                signature = run.accounts[r].sign_message(
                    encode_typed_data(full_message=calculated["typedData"])
                )
                people[r].post(
                    f"/agreements/{candidate['id']}/signatures",
                    {
                        "signer": people[r].wallet,
                        "signature": "0x" + bytes(signature.signature).hex(),
                    },
                )
                return {"signed": True}

            run.once("signature_" + role, sign)
        activation = run.once(
            "activation", lambda: lead.get(f"/agreements/{candidate['id']}/activation")
        )
        ordered_roles = (
            ["client"]
            + sorted([LEAD, SECOND, THIRD], key=lambda r: people[r].wallet)
            + ["resolver"]
        )
        signatures = [
            "0x"
            + bytes(
                run.accounts[r]
                .sign_message(encode_typed_data(full_message=calculated["typedData"]))
                .signature
            ).hex()
            for r in ordered_roles
        ]
        expected_activation = activation_data(
            calculated["typedData"],
            reviewed["client"],
            reviewed["contributors"],
            reviewed["resolver"],
            signatures,
        )
        require(
            activation["to"] == reviewed["registry"] and activation["data"] == expected_activation,
            "ACTIVATION_CALLDATA_MISMATCH",
        )
        run.send("ACTIVATE", "deployer", activation["to"], activation["data"])
        digest = run.report["transactions"]["ACTIVATE"]["txHash"]
        confirmed = lead.post(f"/agreements/{candidate['id']}/confirm", {"txHash": digest})
        require(confirmed["status"] == "confirmed", "ACTIVATION_NOT_CONFIRMED")
        try:
            run.rpc(
                "eth_call",
                [
                    {
                        "from": run.addresses["deployer"],
                        "to": activation["to"],
                        "data": activation["data"],
                    },
                    "latest",
                ],
            )
        except ContractReverted:
            run.report["activationReplayRejected"] = True
        else:
            raise RuntimeError("ACTIVATION_REPLAY_NOT_REJECTED")

        records, batches = {}, {}

        def action(name, role, body):
            person = people[role]
            intent = run.once(
                "intent_" + name,
                lambda: person.post(
                    f"/projects/{pid}/tx-intents",
                    body,
                    headers={"Idempotency-Key": run.report["runId"] + "-" + name},
                ),
            )
            tx = intent["transaction"]
            checked_transaction(run, project["chainProjectId"], role, body, calculated, batches, tx)
            run.send(name, role, tx["to"], tx["data"])
            result = person.post(
                f"/tx-intents/{intent['id']}/broadcast",
                {
                    "txHash": run.report["transactions"][name]["txHash"],
                },
            )
            require(result["status"] == "CONFIRMED", "INTENT_NOT_CONFIRMED")
            return intent

        run.once("balancesBeforeFunding", lambda: balances(run))
        action("APPROVE", "client", {"action": "APPROVE_TOKEN", "milestoneId": MID})
        action("FUND", "client", {"action": "FUND", "milestoneId": MID})
        for role in [LEAD, SECOND, THIRD]:
            person = people[role]
            task = run.once(
                "task_" + role,
                lambda p=person: lead.post(
                    f"/projects/{pid}/tasks",
                    {
                        "milestoneId": MID,
                        "assigneeId": p.user["id"],
                        "title": "Synthetic Aevum report",
                        "acceptanceCriteria": "Recorded upload; no authorship verification.",
                    },
                ),
            )

            def upload(p=person, t=task):
                response = p.http.post(
                    f"/projects/{pid}/evidence/upload",
                    data={
                        "taskId": t["id"],
                        "summary": "Synthetic testnet integration evidence.",
                    },
                    files={
                        "file": (
                            "smoke.txt",
                            b"GuildFlow synthetic owner-authorized test report.\n",
                            "text/plain",
                        )
                    },
                    headers={"Idempotency-Key": run.report["runId"] + "-upload-" + p.role},
                )
                require(response.status_code == 201, "EVIDENCE_UPLOAD_FAILED")
                return response.json()

            record = run.once("record_" + role, upload)
            require(
                record["record"]["verificationLevel"] == "RECORDED", "NO_FAKE_SOURCE_VERIFICATION"
            )
            batch = run.once(
                "batch_" + role,
                lambda p=person, r=record: p.post(
                    f"/projects/{pid}/evidence/batches",
                    {"recordIds": [r["id"]]},
                ),
            )
            records[role], batches[role] = record, batch
            reviewed_proof = (
                ROOT
                / "docs/testing"
                / (("local" if run.local else "aevum") + "-proof-" + role + ".json")
            )
            reviewed_proof.write_text(
                json.dumps(batch, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            run.node("scripts/verify-evidence.mjs", "--file", reviewed_proof)
            action("ANCHOR_" + role, role, {"action": "ANCHOR", "batchId": batch["id"]})
            action(
                "SUBMIT_" + role,
                role,
                {"action": "SUBMIT", "milestoneId": MID, "root": batch["root"]},
            )
            proof = person.get(f"/evidence/{record['id']}/proof?batchId={batch['id']}")
            filename = (
                ROOT
                / "docs/testing"
                / (("local" if run.local else "aevum") + "-proof-" + role + ".json")
            )
            filename.write_text(
                json.dumps(proof, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            verified = run.node(
                "scripts/verify-evidence.mjs",
                "--file",
                filename,
                "--rpc",
                run.url,
                "--registry",
                d["EvidenceRegistry"]["address"],
                "--registry-code-hash",
                d["EvidenceRegistry"]["codeHash"],
                "--chain-id",
                str(run.chain_id),
            )
            run.report.setdefault("independentProofs", {})[role] = json.loads(verified)
            run.save()
        for role in [LEAD, THIRD]:
            action(
                "ACCEPT_" + role,
                "client",
                {"action": "ACCEPT", "milestoneId": MID, "payee": people[role].wallet},
            )
        reason = run.once(
            "reason",
            lambda: client.post(
                f"/projects/{pid}/disputes/draft",
                {
                    "milestoneId": MID,
                    "payee": people[SECOND].wallet,
                    "rationale": "Synthetic partial dispute only.",
                    "evidenceIds": [records[SECOND]["id"]],
                },
            ),
        )
        action(
            "DISPUTE",
            "client",
            {
                "action": "DISPUTE",
                "milestoneId": MID,
                "payee": people[SECOND].wallet,
                "reasonHash": reason["hash"],
            },
        )
        response = run.once(
            "response",
            lambda: people[SECOND].post(
                f"/projects/{pid}/disputes/response-draft",
                {
                    "milestoneId": MID,
                    "payee": people[SECOND].wallet,
                    "rationale": "Synthetic contributor response.",
                    "evidenceIds": [records[SECOND]["id"]],
                },
            ),
        )
        require(
            response["hash"] == "0x" + keccak(response["canonicalDocument"].encode()).hex(),
            "RESPONSE_HASH",
        )

        def rejected(role, body, status):
            reply = people[role].http.post(
                f"/projects/{pid}/tx-intents", json=body, headers={"Idempotency-Key": uuid4().hex}
            )
            require(reply.status_code == status, "EXPECTED_ADVERSARIAL_REJECTION")

        rejected(
            LEAD,
            {
                "action": "RESOLVE",
                "milestoneId": MID,
                "payee": people[SECOND].wallet,
                "awardPayeeUnits": "300000",
                "decisionHash": "0x" + "ad" * 32,
            },
            403,
        )
        rejected(
            "resolver",
            {
                "action": "RESOLVE",
                "milestoneId": MID,
                "payee": people[SECOND].wallet,
                "awardPayeeUnits": "700001",
                "decisionHash": "0x" + "ad" * 32,
            },
            409,
        )
        rejected(LEAD, {"action": "CLAIM", "milestoneId": MID, "payee": people[SECOND].wallet}, 409)
        # Wait for real chain time. Never use evm_increaseTime on public Aevum.
        deadline = time.monotonic() + 180
        while True:
            state = lead.get(f"/projects/{pid}/settlement")
            tranche = next(
                t for t in state["milestones"][0]["tranches"] if t["payee"] == lead.wallet
            )
            now = int(run.rpc("eth_getBlockByNumber", ["latest", False])["timestamp"], 16)
            if now >= int(tranche["acceptedAt"]) + 62:
                break
            require(time.monotonic() < deadline, "REAL_CHALLENGE_CONFIRMATION_WAIT")
            run.progress("Waiting for real challenge deadline; disputed share remains locked.")
            time.sleep(5)
        for role in [LEAD, THIRD]:
            action(
                "CLAIM_" + role,
                role,
                {"action": "CLAIM", "milestoneId": MID, "payee": people[role].wallet},
            )
        if "partialDispute" not in run.report:
            partial = lead.get(f"/projects/{pid}/settlement")
            states = {t["payee"]: t["state"] for t in partial["milestones"][0]["tranches"]}
            require(
                states[people[SECOND].wallet] == "DISPUTED"
                and states[lead.wallet] == "SETTLED"
                and states[people[THIRD].wallet] == "SETTLED",
                "PARTIAL_DISPUTE_ISOLATION",
            )
            run.report["partialDispute"] = partial
            run.save()
        decision = run.once(
            "decision",
            lambda: resolver.post(
                f"/disputes/{reason['id']}/decision-draft",
                {
                    "milestoneId": MID,
                    "payee": people[SECOND].wallet,
                    "awardPayeeUnits": "300000",
                    "rationale": "Synthetic award: 0.3 to payee, 0.4 to client.",
                    "evidenceIds": [records[SECOND]["id"]],
                },
            ),
        )
        action(
            "RESOLVE",
            "resolver",
            {
                "action": "RESOLVE",
                "milestoneId": MID,
                "payee": people[SECOND].wallet,
                "awardPayeeUnits": "300000",
                "decisionHash": decision["hash"],
            },
        )
        action(
            "CLAIM_" + SECOND,
            SECOND,
            {"action": "CLAIM", "milestoneId": MID, "payee": people[SECOND].wallet},
        )
        final = lead.get(f"/projects/{pid}/settlement")
        require(
            final["summary"]
            == {"budget": "2000000", "outstanding": "0", "paid": "1600000", "refunded": "400000"},
            "FINANCIAL_CONSERVATION",
        )
        require(
            final["globalTokenBalance"] == "0" and final["globalOutstanding"] == "0",
            "ESCROW_NOT_EMPTY",
        )
        rejected(
            SECOND, {"action": "CLAIM", "milestoneId": MID, "payee": people[SECOND].wallet}, 409
        )
        final_balances = balances(run)
        before = run.report["steps"]["balancesBeforeFunding"]
        expected = {
            LEAD: 800_000,
            SECOND: 300_000,
            THIRD: 500_000,
            "client": -1_600_000,
            "resolver": 0,
            "deployer": 0,
        }
        require(
            all(int(final_balances[r]) - int(before[r]) == v for r, v in expected.items()),
            "EXACT_TOKEN_BALANCE_DELTAS",
        )
        require(
            sum(map(int, final_balances.values())) == sum(map(int, before.values())),
            "GLOBAL_TOKEN_CONSERVATION",
        )
        run.report.update(
            summary=final["summary"],
            finalSettlement=final,
            finalTokenBalances=final_balances,
            safetyChecks={
                "partialDisputeIsolated": True,
                "unauthorizedResolutionRejected": True,
                "overAwardRejected": True,
                "doublePayoutRejected": True,
                "realChallengeDeadline": True,
            },
            actualGasUsed=str(
                sum(int(t["receipt"]["gasUsed"], 16) for t in run.report["transactions"].values())
            ),
        )
        # Ask the continuous worker to catch up by observing its authenticated read API.
        for _ in range(60):
            sync = lead.get(f"/projects/{pid}/sync")
            run.report["synchronization"] = sync
            if sync["status"] == "CURRENT":
                break
            time.sleep(2)
        require(sync["status"] == "CURRENT", "INDEXER_NOT_CURRENT")
        run.save()
    finally:
        for person in people.values():
            person.http.close()
