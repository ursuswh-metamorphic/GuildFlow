"""Actual Anvil + SMTP sink + PostgreSQL + ASGI API; no production UI or Aevum writes."""

import copy
import json
import os
import re
import subprocess
import time
from pathlib import Path

import httpx
import pytest
from conftest import CHAIN_RPC_URL, manifest_for, setup_team
from test_agreement_api import freeze, typed_signature

from app.agreements.chain import RegistryRPC
from app.auth.mail import SMTPMailer


class SMTPInbox:
    def __init__(self, settings):
        self.delivery = SMTPMailer(settings)
        self.delivered = 0
        self.subjects = {}
        port = int(os.getenv("GUILDFLOW_MAILPIT_HTTP_PORT", "18025"))
        assert 1 <= port <= 65535
        self.origin = f"http://127.0.0.1:{port}"

    def send(self, recipient, subject, body):
        self.delivery.send(recipient, subject, body)
        self.subjects[recipient] = subject
        self.delivered += 1

    def token(self, email):
        for _ in range(20):
            response = httpx.get(self.origin + "/api/v1/messages", timeout=5)
            response.raise_for_status()
            for message in response.json()["messages"]:
                if message["Subject"] == self.subjects[email] and any(
                    address["Address"].casefold() == email for address in message["To"]
                ):
                    detail = httpx.get(
                        self.origin + "/api/v1/message/" + message["ID"], timeout=5
                    ).json()
                    code = re.search(
                        r"\n\n([A-Za-z0-9_-]{43})\n\n", detail["Text"].replace("\r\n", "\n")
                    )
                    if code:
                        return code.group(1)
            time.sleep(0.1)
        raise AssertionError("Expected synthetic SMTP message was not delivered")


@pytest.mark.skipif(
    not os.getenv("GUILDFLOW_RUN_CHAIN_E2E"), reason="Enable actual local Anvil/SMTP E2E explicitly"
)
def test_auth_to_unanimous_registry_activation_and_v2(api):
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
    assert deployment["kind"] == "LOCAL_ANVIL_ONLY" and deployment["chainId"] == 31337
    settings = api.state.settings
    settings.registry_address = deployment["registry"]
    settings.registry_code_hash = deployment["registryCodeHash"]
    settings.escrow_address = deployment["escrow"]
    settings.escrow_code_hash = deployment["escrowCodeHash"]
    settings.evidence_address = deployment["evidence"]
    settings.evidence_code_hash = deployment["evidenceCodeHash"]
    settings.token_address = deployment["token"]
    settings.smtp_host = "127.0.0.1"
    settings.smtp_port = int(os.getenv("GUILDFLOW_TEST_SMTP_PORT", "11025"))
    settings.smtp_starttls = False
    api.state.registry = RegistryRPC(settings)
    api.state.mailer = SMTPInbox(settings)

    def rpc(method, params):
        response = httpx.post(
            CHAIN_RPC_URL,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": method,
                "params": params,
            },
            timeout=10,
        ).json()
        assert "error" not in response, response.get("error")
        return response["result"]

    assert rpc("eth_chainId", []) == "0x7a69"
    people, guild, project = setup_team(api)
    lead = people[0]
    manifest = manifest_for(project, people, int(time.time()))
    candidate = freeze(lead, project, manifest)
    assert candidate.status_code == 201, candidate.text
    candidate = candidate.json()
    report = {
        "kind": "LOCAL_ANVIL_SMTP_POSTGRES_API",
        "chainId": 31337,
        "registry": deployment["registry"],
        "projectId": project["chainProjectId"],
        "synthetic": True,
        "activations": [],
        "status": "RUNNING",
    }

    def execute(current):
        for person in people:
            signed = person.post(
                f"/agreements/{current['id']}/signatures",
                {
                    "signer": person.wallet,
                    "signature": typed_signature(person, current["typedData"]),
                },
            )
            assert signed.status_code == 200, signed.text
        built = lead.get(f"/agreements/{current['id']}/activation")
        assert built.status_code == 200, built.text
        tx = built.json()
        # A separate local relayer executes without recipient/signing authority.
        tx_hash = rpc(
            "eth_sendTransaction",
            [
                {
                    "from": deployment["deployer"],
                    "to": tx["to"],
                    "data": tx["data"],
                    "gas": hex(int(tx["gasEstimate"]) * 2),
                }
            ],
        )
        assert rpc("eth_chainId", []) == "0x7a69"
        rpc("anvil_mine", ["0x2"])
        receipt = rpc("eth_getTransactionReceipt", [tx_hash])
        assert receipt and receipt["status"] == "0x1"
        response = lead.post(f"/agreements/{current['id']}/confirm", {"txHash": tx_hash})
        assert response.status_code == 200, response.text
        assert response.json()["status"] == "confirmed"
        assert response.json()["agreement"]["manifestHash"] == current["manifestHash"]
        report["activations"].append(
            {
                "candidateId": current["id"],
                "version": current["version"],
                "manifestHash": current["manifestHash"],
                "txHash": tx_hash,
                "blockNumber": int(receipt["blockNumber"], 16),
                "blockHash": receipt["blockHash"],
            }
        )
        return response.json()["agreement"]

    first = execute(candidate)
    assert lead.get(f"/projects/{project['id']}").json()["activeVersion"] == "1"
    assert (
        lead.put(f"/projects/{project['id']}/parties", {"parties": project["parties"]}).status_code
        == 409
    )
    assert (
        people[1]
        .post(
            f"/agreements/{candidate['id']}/signatures",
            {
                "signer": people[1].wallet,
                "signature": typed_signature(people[1], candidate["typedData"]),
            },
        )
        .status_code
        == 409
    )
    second_manifest = copy.deepcopy(manifest)
    second_manifest["version"] = "2"
    second_manifest["prevHash"] = first["manifestHash"]
    new_work = copy.deepcopy(second_manifest["milestones"][0])
    new_work["milestoneId"] = "0x" + "02" * 32
    second_manifest["milestones"].append(new_work)
    second = freeze(lead, project, second_manifest, "1")
    assert second.status_code == 201, second.text
    execute(second.json())
    history = lead.get(f"/projects/{project['id']}/agreements").json()["items"]
    assert {int(c["version"]): c["status"] for c in history} == {1: "SUPERSEDED", 2: "ACTIVE"}
    assert next(c for c in history if c["version"] == "1")["manifestHash"] == first["manifestHash"]
    report.update(
        status="PASS",
        smtpMessages=api.state.mailer.delivered,
        fixedPartyCount=5,
        note="Actual local contract activations only; no Aevum transaction, funding or settlement.",
    )
    target = root / "docs/testing/registry-e2e.json"
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
