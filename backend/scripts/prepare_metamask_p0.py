"""Prepare a separate signing-only synthetic project. Never unlock or broadcast."""

import argparse
import copy
import json
import re
import time
from types import SimpleNamespace

import httpx

from scripts.aevum_operator import ROOT, atomic_json, require
from scripts.aevum_scenario import LEAD, PARTIES, Person

BROWSER = "0x2b019e2d429926a0c0678f13cae8818428cce800"
OUTPUT = ROOT / "docs/testing/metamask-advanced.json"


def signing_manifest(original, project, now):
    manifest = copy.deepcopy(original)
    old_lead = "0x0f12709ae4bb04d12ff4a40d8832ccefac5a3ff9"
    manifest.update(
        projectId=project["chainProjectId"],
        version="1",
        prevHash="0x" + "00" * 32,
        title=project["name"],
        scope="Synthetic browser-wallet signature test. No activation or funding in this scenario.",
        acceptanceCriteria=(
            "Verify/reject an exact EIP-712 commitment with the dedicated browser wallet."
        ),
        signDeadline=str(now + 2 * 86400),
    )
    manifest["contributors"] = sorted(
        BROWSER if wallet == old_lead else wallet for wallet in manifest["contributors"]
    )
    for milestone in manifest["milestones"]:
        milestone["submissionDeadline"] = str(now + 7 * 86400)
        for allocation in milestone["allocations"]:
            if allocation["payee"] == old_lead:
                allocation["payee"] = BROWSER
        milestone["allocations"].sort(key=lambda allocation: allocation["payee"])
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-signature", action="store_true")
    parser.add_argument("--mailpit-port", type=int, default=18025)
    options = parser.parse_args()
    require(1 <= options.mailpit_port <= 65535, "INVALID_LOCAL_MAILPIT_PORT")
    original = json.loads((ROOT / "docs/testing/aevum-live.json").read_text())
    addresses = {**original["wallets"], LEAD: BROWSER}
    run = SimpleNamespace(
        addresses=addresses,
        chain_id=44005,
        report=original,
        accounts={},
        http=httpx.Client(timeout=30),
    )
    run.mailpit_url = f"http://127.0.0.1:{options.mailpit_port}"
    # Person may reuse already verified wallet links. Empty accounts makes any
    # attempt to sign programmatically impossible; this helper never loads keys.
    people = {}
    try:
        for role in PARTIES:
            people[role] = Person(run, role)
        lead = people[LEAD]
        result = json.loads(OUTPUT.read_text()) if OUTPUT.exists() else {}
        old_project = lead.get("/projects/" + original["projectId"])
        if "projectId" not in result:
            project = lead.post(
                f"/guilds/{old_project['guildId']}/projects",
                {
                    "name": "MetaMask P0 signing-only",
                    "chainId": 44005,
                    "leadWalletAddress": BROWSER,
                },
            )
            result = {
                "kind": "ACTUAL_METAMASK_SIGNING_PREPARATION",
                "projectId": project["id"],
                "browserWallet": BROWSER,
                "chainId": 44005,
                "transactionsSent": 0,
                "activationAuthorized": False,
                "originalProjectUnchanged": True,
            }
            atomic_json(OUTPUT, result)
        pid = result["projectId"]
        project = lead.get("/projects/" + pid)
        if "candidateId" not in result:
            for role in PARTIES[1:]:
                actor = people[role]
                if any(p["userId"] == actor.user["id"] for p in project["parties"]):
                    continue
                lead.post(
                    f"/guilds/{project['guildId']}/invites",
                    {
                        "email": actor.email,
                        "projectId": pid,
                        "role": "CLIENT"
                        if role == "client"
                        else "RESOLVER"
                        if role == "resolver"
                        else "CONTRIBUTOR",
                    },
                )
                actor.post(
                    "/invites/accept", {"token": actor.mail_token(), "walletAddress": actor.wallet}
                )
            project = lead.get("/projects/" + pid)
            originals = lead.get(f"/projects/{original['projectId']}/agreements")["items"]
            source = next(row["manifest"] for row in originals if row["status"] == "ACTIVE")
            candidates = lead.get(f"/projects/{pid}/agreements")["items"]
            candidate = next((row for row in candidates if row["status"] == "SIGNING"), None)
            if candidate is None:
                candidate = lead.post(
                    f"/projects/{pid}/agreements/freeze",
                    {
                        "baseVersion": "0",
                        "manifest": signing_manifest(source, project, int(time.time())),
                    },
                )
            result.update(
                candidateId=candidate["id"],
                manifestHash=candidate["manifestHash"],
                typedDigest=candidate["typedDigest"],
                signDeadline=candidate["manifest"]["signDeadline"],
            )
        candidate = next(
            row
            for row in lead.get(f"/projects/{pid}/agreements")["items"]
            if row["id"] == result["candidateId"]
        )
        require(candidate["typedData"]["domain"]["chainId"] == 44005, "WRONG_TYPED_CHAIN")
        require(project["activeVersion"] == "0", "TEST_PROJECT_MUST_REMAIN_UNACTIVATED")
        result["browserSignatureVerifiedByBackend"] = any(
            row["signer"] == BROWSER for row in candidate["signatures"]
        )
        result["signaturesCollected"] = len(candidate["signatures"])
        if options.verify_signature:
            require(result["browserSignatureVerifiedByBackend"], "OWNER_TYPED_SIGNATURE_PENDING")
        atomic_json(OUTPUT, result)
        print(json.dumps(result))
    finally:
        for actor in people.values():
            actor.post("/auth/logout")
            actor.http.close()
        run.http.close()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        code = str(error).split("/", 1)[0]
        if not re.fullmatch(r"[A-Z0-9_]{1,100}", code):
            code = type(error).__name__
        print("STOPPED_SAFELY: " + code)
        raise SystemExit(1) from None
