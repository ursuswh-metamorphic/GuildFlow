import json

from eth_keys.exceptions import BadSignature
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agreements.chain import activation_data
from app.agreements.manifest import AgreementManifest, commitments
from app.agreements.models import AgreementCandidate, AgreementSignature, AgreementTerm
from app.agreements.safety import check_amendment
from app.api.schemas import AgreementView, SignatureView, TermsView
from app.auth.crypto import recover_typed, typed_digest
from app.core.errors import APIError, conflict, missing
from app.projects.access import project_access, require_wallet
from app.projects.models import Project, ProjectParty
from app.projects.service import parties


def candidate_access(db: Session, candidate_id, identity, lock: bool = False):
    candidate = db.get(AgreementCandidate, candidate_id)
    if candidate is None:
        raise missing()
    project = project_access(db, candidate.project_id, identity, lock=lock)
    # Lock the project before the candidate consistently across freeze/sign/confirmation.
    if lock:
        db.refresh(candidate, with_for_update=True)
    return candidate, project


def view(db: Session, candidate: AgreementCandidate) -> AgreementView:
    from app.reconciliation.service import canonical_activation

    event = canonical_activation(db, candidate)
    visible = candidate.status in {"ACTIVE", "SUPERSEDED"}
    rows = db.scalars(
        select(AgreementTerm)
        .where(AgreementTerm.agreement_id == candidate.id)
        .order_by(AgreementTerm.milestone_id)
    ).all()
    signatures = db.scalars(
        select(AgreementSignature)
        .where(AgreementSignature.agreement_id == candidate.id)
        .order_by(AgreementSignature.signer_address)
    ).all()
    return AgreementView(
        id=candidate.id,
        projectId=candidate.project_id,
        version=str(int(candidate.version)),
        status=candidate.status,
        manifest=AgreementManifest.model_validate_json(candidate.manifest_jcs),
        canonicalManifest=candidate.manifest_jcs,
        manifestHash=candidate.manifest_hash,
        termsRoot=candidate.terms_root,
        partiesHash=candidate.parties_hash,
        typedDigest=candidate.typed_digest,
        typedData=candidate.typed_data,
        terms=[
            TermsView(
                milestoneId=t.milestone_id, leaf=t.leaf_hash, proof=t.proof, values=t.encoded_terms
            )
            for t in rows
        ],
        signatures=[
            SignatureView(signer=s.signer_address, signature=s.signature) for s in signatures
        ],
        confirmedTx=(event.tx_hash if event else candidate.confirmed_tx) if visible else None,
        confirmedBlock=(event.block_number if event else candidate.confirmed_block)
        if visible
        else None,
        confirmedBlockHash=(event.block_hash if event else candidate.confirmed_block_hash)
        if visible
        else None,
        historicalConfirmation={
            "txHash": candidate.confirmed_tx,
            "blockNumber": candidate.confirmed_block,
            "blockHash": candidate.confirmed_block_hash,
        }
        if candidate.confirmed_tx
        else None,
    )


def current_snapshot(registry, project):
    latest = registry.snapshot(project)
    confirmed = registry.snapshot(project, confirmed=True)
    if (
        latest["version"] != confirmed["version"]
        or latest["manifestHash"] != confirmed["manifestHash"]
    ):
        raise conflict("A registry activation is still awaiting confirmations.")
    return confirmed


def check_parties(db: Session, project: Project, manifest: AgreementManifest) -> list[ProjectParty]:
    rows = parties(db, project)
    clients = [p for p in rows if p.role == "CLIENT"]
    members = [p for p in rows if p.role == "CONTRIBUTOR"]
    resolvers = [p for p in rows if p.role == "RESOLVER"]
    if (
        len(clients) != 1
        or len(resolvers) != 1
        or not 2 <= len(members) <= 5
        or not any(p.user_id == project.lead_user_id for p in members)
    ):
        raise APIError(
            422, "INCOMPLETE_PARTIES", "Assign all fixed project parties before freezing."
        )
    if (
        manifest.client != clients[0].wallet_address
        or manifest.resolver != resolvers[0].wallet_address
        or manifest.contributors != sorted(p.wallet_address for p in members)
    ):
        raise APIError(
            422, "PARTIES_MISMATCH", "The manifest must match the project parties exactly."
        )
    for party in rows:
        require_wallet(db, party.user_id, project.chain_id, party.wallet_address)
    return rows


def freeze(db, project, payload, registry, settings):
    manifest = payload.manifest
    if project.status == "ARCHIVED":
        raise conflict("Archived projects cannot create signing candidates.")
    if project.registry_address is None:
        project.registry_address = settings.registry_address
        project.registry_code_hash = settings.registry_code_hash
        project.escrow_address = settings.escrow_address
        project.token_address = settings.token_address
        project.escrow_code_hash = settings.escrow_code_hash
        project.evidence_address = settings.evidence_address
        project.evidence_code_hash = settings.evidence_code_hash
    if (
        str(project.chain_id) != manifest.chainId
        or project.chain_project_id != manifest.projectId
        or project.registry_address != manifest.registry
        or project.escrow_address != manifest.escrow
        or project.name != manifest.title
    ):
        raise APIError(
            422,
            "PROJECT_MISMATCH",
            "The manifest must match the configured project and deployment.",
        )
    snapshot = current_snapshot(registry, project)
    if (
        int(payload.baseVersion) != snapshot["version"]
        or int(manifest.version) != snapshot["version"] + 1
    ):
        raise conflict("The base agreement version is stale.")
    if manifest.prevHash != snapshot["manifestHash"]:
        raise APIError(422, "PREVIOUS_HASH_MISMATCH", "Use the previous active manifestHash.")
    if int(manifest.signDeadline) <= snapshot["timestamp"]:
        raise APIError(422, "SIGNATURE_EXPIRED", "The signing deadline must be in the future.")
    registry.validate_token(project)
    if any(m.token != project.token_address for m in manifest.milestones):
        raise APIError(422, "TOKEN_MISMATCH", "Use the project's immutable configured token.")
    party_rows = check_parties(db, project, manifest)
    for party in party_rows:
        registry.require_eoa(party.wallet_address)
    live = db.scalar(
        select(AgreementCandidate)
        .where(
            AgreementCandidate.project_id == project.id,
            AgreementCandidate.status.in_(["SIGNING", "SUBMITTED"]),
        )
        .with_for_update()
    )
    if live:
        if (
            int(live.version) <= snapshot["version"]
            or int(live.sign_deadline) <= snapshot["timestamp"]
        ):
            live.status = "STALE"
            db.flush()
        else:
            raise conflict("An unexpired signing candidate already exists.")
    existing_ids = set()
    if snapshot["version"]:
        previous = db.scalar(
            select(AgreementCandidate).where(
                AgreementCandidate.project_id == project.id,
                AgreementCandidate.version == snapshot["version"],
                AgreementCandidate.status.in_(["ACTIVE", "SUPERSEDED"]),
            )
        )
        if previous is None or previous.manifest_hash != snapshot["manifestHash"]:
            raise conflict("Import/reconcile the active immutable manifest before amending it.")
        old = json.loads(previous.manifest_jcs)
        existing_ids = {m["milestoneId"] for m in old["milestones"]}
    check_amendment(db, project, manifest, registry)
    if any(
        int(m.submissionDeadline) <= snapshot["timestamp"]
        for m in manifest.milestones
        if m.milestoneId not in existing_ids
    ):
        raise APIError(422, "SUBMISSION_EXPIRED", "New milestone deadlines must be in the future.")
    result = commitments(manifest)
    from app.work_items.policy import bind_proposal

    candidate = AgreementCandidate(
        project_id=project.id,
        proposal_id=bind_proposal(db, project, payload),
        version=int(manifest.version),
        prev_hash=manifest.prevHash,
        manifest_jcs=result["canonical"],
        manifest_hash=result["manifestHash"],
        terms_root=result["termsRoot"],
        parties_hash=result["partiesHash"],
        typed_digest=typed_digest(result["typedData"]),
        typed_data=result["typedData"],
        sign_deadline=int(manifest.signDeadline),
        parties_snapshot=[
            {"userId": str(p.user_id), "wallet": p.wallet_address, "role": p.role}
            for p in party_rows
        ],
    )
    db.add(candidate)
    db.flush()
    for term in result["terms"]:
        db.add(
            AgreementTerm(
                agreement_id=candidate.id,
                milestone_id=term["milestoneId"],
                leaf_hash=term["leaf"],
                proof=term["proof"],
                encoded_terms=term["values"],
            )
        )
    db.flush()
    return candidate


def ensure_signable(db, candidate, project, registry):
    if candidate.status not in {"SIGNING", "SUBMITTED"}:
        raise conflict("This candidate is not available for signing or activation.")
    snapshot = current_snapshot(registry, project)
    if (
        int(candidate.version) != snapshot["version"] + 1
        or candidate.prev_hash != snapshot["manifestHash"]
        or int(candidate.sign_deadline) <= snapshot["timestamp"]
    ):
        raise conflict("This candidate is stale or expired.")
    rebuilt = commitments(AgreementManifest.model_validate_json(candidate.manifest_jcs))
    check_amendment(
        db, project, AgreementManifest.model_validate_json(candidate.manifest_jcs), registry
    )
    if (
        candidate.manifest_jcs != rebuilt["canonical"]
        or candidate.manifest_hash != rebuilt["manifestHash"]
        or candidate.terms_root != rebuilt["termsRoot"]
        or candidate.parties_hash != rebuilt["partiesHash"]
        or candidate.typed_data != rebuilt["typedData"]
        or candidate.typed_digest != typed_digest(rebuilt["typedData"])
    ):
        raise APIError(
            503, "COMMITMENT_CORRUPT", "The frozen commitment failed integrity verification."
        )


def collect_signature(db, candidate, project, payload, identity, registry):
    ensure_signable(db, candidate, project, registry)
    party = next(
        (
            p
            for p in candidate.parties_snapshot
            if p["userId"] == str(identity.user.id) and p["wallet"] == payload.signer
        ),
        None,
    )
    if party is None:
        raise APIError(403, "FORBIDDEN_SIGNER", "Sign only with your own fixed project wallet.")
    require_wallet(db, identity.user.id, project.chain_id, payload.signer)
    registry.require_eoa(payload.signer)
    try:
        recovered = recover_typed(candidate.typed_data, payload.signature)
    except (ValueError, TypeError, BadSignature):
        raise APIError(422, "INVALID_SIGNATURE", "The agreement signature is invalid.") from None
    if recovered != payload.signer:
        raise APIError(
            422,
            "INVALID_SIGNATURE",
            "The agreement signature does not match the frozen commitment.",
        )
    existing = db.scalar(
        select(AgreementSignature).where(
            AgreementSignature.agreement_id == candidate.id,
            AgreementSignature.signer_address == payload.signer,
        )
    )
    if existing is None:
        db.add(
            AgreementSignature(
                agreement_id=candidate.id,
                user_id=identity.user.id,
                signer_address=payload.signer,
                typed_digest=candidate.typed_digest,
                signature=payload.signature.lower(),
            )
        )
        db.flush()


def build_activation(db, candidate, project, identity, registry):
    ensure_signable(db, candidate, project, registry)
    manifest = AgreementManifest.model_validate_json(candidate.manifest_jcs)
    signatures = {
        s.signer_address: s.signature
        for s in db.scalars(
            select(AgreementSignature).where(AgreementSignature.agreement_id == candidate.id)
        ).all()
    }
    order = [manifest.client, *manifest.contributors, manifest.resolver]
    if set(signatures) != set(order):
        raise conflict("Every fixed party, including the resolver, must sign before activation.")
    actor_party = next(
        (p for p in candidate.parties_snapshot if p["userId"] == str(identity.user.id)), None
    )
    if actor_party is None:
        raise APIError(403, "FORBIDDEN", "A fixed project party is required.")
    data = activation_data(
        candidate.typed_data,
        manifest.client,
        manifest.contributors,
        manifest.resolver,
        [signatures[a] for a in order],
    )
    gas = registry.simulate(project, data, actor_party["wallet"])
    return data, actor_party["wallet"], gas


def confirm(db, candidate, project, tx_hash, registry):
    if candidate.confirmed_tx:
        from app.reconciliation.service import canonical_activation

        event = canonical_activation(db, candidate)
        if (event.tx_hash if event else candidate.confirmed_tx) != tx_hash:
            raise conflict("This candidate already has a different confirmed activation.")
        registry.verify_project_projection(db, project)
        return True
    confirmation = registry.confirmation(project, candidate, tx_hash)
    if confirmation is None:
        return False
    active = confirmation["active"]
    manifest = AgreementManifest.model_validate_json(candidate.manifest_jcs)
    if (
        active["client"] != manifest.client
        or active["contributors"] != manifest.contributors
        or active["resolver"] != manifest.resolver
        or active["version"] < int(candidate.version)
    ):
        raise conflict("The activated party set does not match this frozen candidate.")
    others = db.scalars(
        select(AgreementCandidate).where(
            AgreementCandidate.project_id == project.id, AgreementCandidate.id != candidate.id
        )
    ).all()
    for other in others:
        if other.status == "ACTIVE" and int(other.version) < active["version"]:
            other.status = "SUPERSEDED"
        elif other.status in {"SIGNING", "SUBMITTED"} and int(other.version) <= active["version"]:
            other.status = "STALE"
    db.flush()
    candidate.status = "ACTIVE" if active["version"] == int(candidate.version) else "SUPERSEDED"
    candidate.confirmed_tx = tx_hash
    candidate.confirmed_block = confirmation["blockNumber"]
    candidate.confirmed_block_hash = confirmation["blockHash"]
    project.active_version = max(int(project.active_version), active["version"])
    project.status = "ACTIVE"
    from app.work_items.policy import activated_proposals

    activated_proposals(db, candidate, active["version"])
    db.flush()
    return True


def import_confirmed(db, project, manifest, registry):
    """Import an immutable narrative only after its exact hash is canonically indexed."""
    from app.reconciliation.models import ChainSync
    from app.reconciliation.service import canonical_activation, project_agreements

    state = db.get(ChainSync, project.id)
    if not state or state.status not in {"CURRENT", "NEEDS_MANIFEST"}:
        raise conflict("Wait for canonical chain backfill before importing an external manifest.")
    if (
        manifest.projectId != project.chain_project_id
        or manifest.chainId != str(project.chain_id)
        or manifest.registry != project.registry_address
        or manifest.escrow != project.escrow_address
        or any(m.token != project.token_address for m in manifest.milestones)
    ):
        raise conflict("Manifest deployment does not match this project.")
    party_rows = check_parties(db, project, manifest)
    result = commitments(manifest)
    candidate = db.scalar(
        select(AgreementCandidate).where(
            AgreementCandidate.project_id == project.id,
            AgreementCandidate.manifest_hash == result["manifestHash"],
        )
    )
    fresh = candidate is None
    if fresh:
        candidate = AgreementCandidate(
            project_id=project.id,
            version=int(manifest.version),
            prev_hash=manifest.prevHash,
            manifest_jcs=result["canonical"],
            manifest_hash=result["manifestHash"],
            terms_root=result["termsRoot"],
            parties_hash=result["partiesHash"],
            typed_digest=typed_digest(result["typedData"]),
            typed_data=result["typedData"],
            sign_deadline=int(manifest.signDeadline),
            status="STALE",
            parties_snapshot=[
                {"userId": str(p.user_id), "wallet": p.wallet_address, "role": p.role}
                for p in party_rows
            ],
        )
    event = canonical_activation(db, candidate)
    if event is None:
        raise conflict("No verified canonical activation commits this exact manifest and terms.")
    block = registry.rpc("eth_getBlockByNumber", [hex(event.block_number), False])
    if not block or block["hash"] != event.block_hash:
        raise APIError(503, "CHAIN_REORG", "The imported activation is no longer canonical.")
    if registry.confirmation(project, candidate, event.tx_hash) is None:
        raise conflict("The external activation is still awaiting confirmations.")
    if fresh:
        candidate.confirmed_tx, candidate.confirmed_block = event.tx_hash, event.block_number
        candidate.confirmed_block_hash = event.block_hash
        db.add(candidate)
        db.flush()
        for term in result["terms"]:
            db.add(
                AgreementTerm(
                    agreement_id=candidate.id,
                    milestone_id=term["milestoneId"],
                    leaf_hash=term["leaf"],
                    proof=term["proof"],
                    encoded_terms=term["values"],
                )
            )
        db.flush()
    project_agreements(db, project, state, registry)
    state.status = "NEEDS_MANIFEST" if state.missing_manifests else "CURRENT"
    return candidate
