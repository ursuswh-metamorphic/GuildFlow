"""Functional loopback release readback, no signing/model calls or financial mutations."""

import argparse
import json
from pathlib import Path

import httpx
from eth_hash.auto import keccak

from app.protocol.hashing import evidence_leaf, record_hash, verify_proof
from scripts.operator_http import synthetic_session


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expect-settled", action="store_true")
    parser.add_argument("--output", default="release-demo-verification.json")
    args = parser.parse_args()
    assert Path(args.output).name == args.output
    origin = "http://localhost:3100"
    assert httpx.get(origin).status_code == 200
    ready = httpx.get("http://127.0.0.1:8100/health/ready").json()
    if ready["status"] != "ready":
        failure = {
            "kind": "ACTUAL_LOOPBACK_RELEASE_READINESS_FAILURE",
            "readiness": ready,
            "financialReadback": "NOT_AVAILABLE_WHILE_READINESS_FAILED",
            "providerRequests": 0,
        }
        (Path(__file__).parents[2] / "docs/testing" / args.output).write_text(
            json.dumps(failure, indent=2) + "\n"
        )
        print(json.dumps(failure))
        raise SystemExit(1)
    assert httpx.get(origin + "/api/v1/me").status_code == 401
    with synthetic_session("demo-lead@example.com", origin, "http://127.0.0.1:28026") as (
        client,
        _,
    ):

        def get(route):
            response = client.get("/api/v1" + route)
            assert response.status_code == 200
            return response.json()

        project = next(
            p
            for p in get("/projects")["items"]
            if p["name"] == "Synthetic Docker protected settlement"
        )
        assert project["chainId"] == 31337 and project["activeVersion"] == "1"
        prefix = f"/projects/{project['id']}"
        settlement = get(prefix + "/settlement")
        intelligence = get(prefix + "/intelligence")
        assert intelligence["providerConfigured"] is False
        agreement = next(a for a in get(prefix + "/agreements")["items"] if a["status"] == "ACTIVE")
        evidence = get(prefix + "/evidence")["items"]
        for item in evidence:
            raw = client.get("/api/v1/evidence/" + item["id"] + "/snapshot")
            assert (
                raw.status_code == 200 and "0x" + keccak(raw.content).hex() == item["contentHash"]
            )
            batch = get("/evidence/" + item["id"] + "/proof")
            inclusion = next(r for r in batch["records"] if r["id"] == item["id"])
            assert batch["status"] == "CONFIRMED"
            digest = record_hash(inclusion["record"])
            assert "0x" + digest.hex() == item["recordHash"]
            assert "0x" + evidence_leaf(digest).hex() == inclusion["leaf"]
            assert verify_proof(
                evidence_leaf(digest),
                [bytes.fromhex(p[2:]) for p in inclusion["proof"]],
                bytes.fromhex(batch["root"][2:]),
            )
        report = {
            "kind": "ACTUAL_LOOPBACK_RELEASE_FUNCTIONAL_VERIFICATION",
            "scriptedSyntheticDemo": True,
            "humanAcceptance": False,
            "chainId": 31337,
            "projectId": project["id"],
            "partyCount": len(project["parties"]),
            "agreementVersion": project["activeVersion"],
            "agreementSignatures": len(agreement["signatures"]),
            "readiness": ready,
            "authenticatedSmtpReadback": True,
            "anonymousAccessDenied": True,
            "summary": settlement["summary"],
            "evidenceCount": len(get(prefix + "/evidence")["items"]),
            "decryptedSnapshotHashesVerified": len(evidence),
            "independentMerkleProofsVerified": len(evidence),
            "trancheStates": [t["state"] for m in settlement["milestones"] for t in m["tranches"]],
            "aiEnabled": False,
            "providerRequests": 0,
            "publicTransactions": 0,
        }
        if args.expect_settled:
            assert report["summary"] == {
                "budget": "2000000",
                "outstanding": "0",
                "paid": "1600000",
                "refunded": "400000",
            }
            assert report["evidenceCount"] == 3
    target = Path(__file__).parents[2] / "docs/testing" / args.output
    target.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
