"""New ephemeral synthetic attestation keys only; no wallet/owner credentials or egress."""

import hashlib
import time
from uuid import uuid4

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from test_contribution_content import content, report

from app.intelligence.contribution import WitnessAttestation
from app.intelligence.graph import digest


def envelope(project, evidence, selection, criterion):
    key = Ed25519PrivateKey.generate()  # ephemeral synthetic test identity, never persisted
    payload = {
        **report(evidence, selection["obligationId"]),
        "issuerId": "synthetic-ci",
        "projectId": project["id"],
        "runId": uuid4().hex,
        "criterionHash": hashlib.sha256(criterion.encode()).hexdigest(),
        "expiresAt": int(time.time()) + 600,
        "attestationSignature": "0" * 128,
    }
    model = WitnessAttestation.model_validate(payload)
    signed = (
        b"GuildFlow/FunctionalWitness/v1\n"
        + digest(model.model_dump(mode="json", exclude={"attestationSignature"})).encode()
    )
    payload["attestationSignature"] = key.sign(signed).hex()
    return key, payload


def test_attested_execution_record_requires_exact_artifact_criterion_trust_and_signature(api):
    people, project, base, evidence, selection, preview = content(api)
    key, payload = envelope(project, evidence, selection, preview["acceptanceCriterion"])
    lead = people[0]
    assert lead.post(base + "/witness-attestations", payload).status_code == 403
    api.state.settings.functional_verification_public_keys = {
        "synthetic-ci": key.public_key().public_bytes_raw().hex()
    }
    wrong = {**payload, "attestationSignature": "ab" * 64}
    assert lead.post(base + "/witness-attestations", wrong).status_code == 422
    assert (
        lead.post(
            base + "/witnesses",
            {**report(evidence, selection["obligationId"]), "attestationVerified": True},
        ).status_code
        == 422
    )
    created = lead.post(base + "/witness-attestations", payload)
    assert created.status_code == 201, created.text
    witness = created.json()
    assert witness["trust"] == "AUTHENTICATED_EXECUTION_RECORD" and not witness["humanAcceptance"]
    assert not witness["financialAuthority"]
    assert lead.post(base + "/witness-attestations", payload).json()["id"] == witness["id"]
    selected = {**selection, "witnessIds": [witness["id"]]}
    reviewed = lead.post(base + "/assessments/preview", selected)
    assert reviewed.status_code == 200, reviewed.text
    source = next(
        s for s in reviewed.json()["selectedSources"] if s["kind"] == "FUNCTIONAL_WITNESS"
    )
    assert source["trust"] == "AUTHENTICATED_EXECUTION_RECORD"
    assert payload["attestationSignature"] not in source["text"]
    api.state.settings.functional_verification_public_keys = {}
    assert lead.post(base + "/assessments/preview", selected).status_code == 409
    # Historical observation remains inspectable, explicitly authenticated at collection.
    assert lead.get(base + "/witnesses").json()[0]["id"] == witness["id"]


def test_attestation_expired_substituted_criterion_and_run_replay_fail_closed(api):
    people, project, base, evidence, selection, preview = content(api)
    key, payload = envelope(project, evidence, selection, preview["acceptanceCriterion"])
    api.state.settings.functional_verification_public_keys = {
        "synthetic-ci": key.public_key().public_bytes_raw().hex()
    }
    lead = people[0]
    assert (
        lead.post(
            base + "/witness-attestations", {**payload, "expiresAt": int(time.time()) - 1}
        ).status_code
        == 409
    )
    assert (
        lead.post(
            base + "/witness-attestations", {**payload, "criterionHash": "ab" * 32}
        ).status_code
        == 409
    )
    assert lead.post(base + "/witness-attestations", payload).status_code == 201
    changed = {**payload, "summary": "Substituted result under the same issuer and run ID"}
    model = WitnessAttestation.model_validate(changed)
    changed["attestationSignature"] = key.sign(
        b"GuildFlow/FunctionalWitness/v1\n"
        + digest(model.model_dump(mode="json", exclude={"attestationSignature"})).encode()
    ).hex()
    assert lead.post(base + "/witness-attestations", changed).status_code == 409
