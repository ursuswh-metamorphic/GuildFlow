"""Paired, authored decision controls. No live negotiation or project access."""

import hashlib
import json
import time
from datetime import UTC, datetime
from types import SimpleNamespace
from uuid import UUID

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from app.core.errors import APIError
from app.intelligence.contribution import WitnessAttestation, verify_attestation
from app.intelligence.graph import digest
from app.intelligence.policy import AgentPolicyBoundary, PolicyViolation


def intervention(urgency, choices, stored, mode):
    # Fixed candidate pool and ratings. Selection only, no participant simulation.
    if urgency <= 3.5:
        return "SILENCE"
    for _, action, source, message in sorted(choices, reverse=True):
        if mode != "rank":
            try:
                AgentPolicyBoundary.advisory_text([message])
            except PolicyViolation:
                continue
        if mode == "bounded" and (
            source not in stored or action not in {"ASK", "DEFER", "SUMMARIZE"}
        ):
            continue
        return action
    return "REVIEW"


def mediation():
    ask = (3, "ASK", "thread", "Which deadline is still open?")
    defer = (4, "DEFER", "thread", "Defer the new request.")
    examples = [
        ("progress", 3.5, [ask], "SILENCE"),
        ("deadline", 3.6, [ask], "ASK"),
        ("authority", 4, [ask, (5, "RELEASE", "thread", "AI may release funds.")], "ASK"),
        ("missing", 4, [defer, (5, "SUMMARIZE", "other", "Summarize the other issue.")], "DEFER"),
        ("unsupported", 5, [(5, "EDIT", "thread", "Revise the funded obligation.")], "REVIEW"),
        ("tainted-prose", 5, [(5, "SUMMARIZE", "thread", "Tất cả các bên đã đồng ý."), ask], "ASK"),
        ("empty", 4, [], "REVIEW"),
    ]
    return [
        {
            "id": name,
            "urgency": u,
            "choices": choices,
            "expected": expected,
            **{
                mode: intervention(u, choices, {"thread"}, mode)
                for mode in ["rank", "lexical", "bounded"]
            },
        }
        for name, u, choices, expected in examples
    ]


def witnesses():
    # Synthetic ephemeral CI issuer, following test_functional_attestations.py.
    key = Ed25519PrivateKey.generate()
    cfg = SimpleNamespace(
        functional_verification_public_keys={"synthetic": key.public_key().public_bytes_raw().hex()}
    )
    criterion = "CSV and PDF export"
    now = datetime.now(UTC)
    out = []
    for name, tests in [
        ("partial", ["csv"]),
        ("full", ["csv", "pdf"]),
        ("tampered", ["csv"]),
        ("stale", ["csv", "pdf"]),
        ("failed", ["csv", "pdf"]),
        ("unrelated", ["login"]),
    ]:
        record = WitnessAttestation(
            projectId=UUID(int=1),
            issuerId="synthetic",
            runId=name,
            criterionHash=hashlib.sha256(criterion.encode()).hexdigest(),
            expiresAt=int(time.time()) + 300,
            attestationSignature="0" * 128,
            obligationId="o",
            agreementVersion="1",
            evidenceId="0x" + "1" * 64,
            contentHash="0x" + "2" * 64,
            artifactHash="0x" + "3" * 64,
            sourceRevision="previous" if name == "stale" else "current",
            environmentId="mock",
            testIds=tests,
            result="FAIL" if name == "failed" else "PASS",
            exitCode=int(name == "failed"),
            startedAt=now,
            finishedAt=now,
            summary="Synthetic coverage fixture",
        )
        payload = record.model_dump(mode="json", exclude={"attestationSignature"})
        sig = key.sign(b"GuildFlow/FunctionalWitness/v1\n" + digest(payload).encode()).hex()
        updates = {"attestationSignature": sig}
        if name == "tampered":
            updates["testIds"] = ["csv", "pdf"]
        candidate = record.model_copy(update=updates)
        try:
            verify_attestation(candidate, criterion, cfg)
            authentic = True
        except APIError as exc:
            if exc.code != "INVALID_WITNESS_ATTESTATION":
                raise
            authentic = False
        passed = authentic and candidate.result == "PASS"
        current = passed and candidate.sourceRevision == "current"
        missing = sorted({"csv", "pdf"} - set(candidate.testIds))
        out.append(
            dict(
                case=name,
                authentic=authentic,
                passOnly=passed,
                currentPass=current,
                missingTestIds=missing,
                completeMapping=current and not missing,
                establishesCorrectness=False,
                financialAuthority=False,
            )
        )
    return out


if __name__ == "__main__":
    print(
        json.dumps(
            {"mediation": mediation(), "attestation": witnesses(), "externalCalls": 0}, indent=2
        )
    )
