import json
import secrets
from datetime import UTC, datetime

from eth_hash.auto import keccak
from sqlalchemy import select
from sqlalchemy.orm import aliased

from app.core.errors import APIError, conflict, missing
from app.evidence.models import Evidence, EvidenceBatch, EvidenceProof
from app.evidence.storage import decrypt, encrypt
from app.integrations.models import GithubIdentity, GithubIntegration
from app.projects.models import ProjectParty
from app.protocol.hashing import canonical_bytes, evidence_leaf, verify_proof
from app.protocol.schemas import EvidenceRecord
from app.work_items.models import Task


def task_scope(db, project, task_id, user_id):
    task = db.get(Task, task_id)
    party = db.get(ProjectParty, (project.id, user_id))
    if task is None or task.project_id != project.id:
        raise missing()
    if not party or party.role != "CONTRIBUTOR" or task.assignee_id != user_id:
        raise APIError(
            403, "EVIDENCE_OWNER_REQUIRED", "Collect evidence only for your assigned contribution."
        )
    if not project.chain_project_id:
        raise conflict("Assign the project client namespace before recording evidence.")
    return task, party


def record(
    db,
    project,
    task,
    party,
    raw,
    settings,
    source_type,
    source_id,
    revision,
    actor_id,
    level,
    summary,
    metadata,
    supersedes=None,
):
    content = "0x" + keccak(raw).hex()
    existing = db.scalar(
        select(Evidence).where(
            Evidence.project_id == project.id,
            Evidence.task_id == task.id,
            Evidence.contributor_id == party.user_id,
            Evidence.source_id == source_id,
            Evidence.source_revision == revision,
            Evidence.content_hash == content,
            Evidence.verification_level == level,
        )
    )
    if existing:
        return existing
    if supersedes:
        previous = db.get(Evidence, supersedes)
        if (
            not previous
            or previous.project_id != project.id
            or previous.contributor_id != party.user_id
            or previous.task_id != task.id
        ):
            raise missing()
    eid = "0x" + secrets.token_hex(32)
    payload = EvidenceRecord(
        evidenceId=eid,
        projectId=project.chain_project_id,
        milestoneId=task.milestone_id,
        taskId=str(task.id),
        contributor=party.wallet_address,
        sourceType=source_type,
        sourceId=source_id,
        sourceRevision=revision,
        sourceActorId=actor_id,
        observedAt=str(int(datetime.now(UTC).timestamp())),
        verificationLevel=level,
        contentHash=content,
        supersedes=supersedes,
        summary=summary,
    )
    canonical = canonical_bytes(payload.model_dump())
    metadata = {
        **metadata,
        "taskRevision": task.revision,
        "taskTitle": task.title,
        "taskAcceptanceCriteria": task.acceptance_criteria,
    }
    row = Evidence(
        id=eid,
        project_id=project.id,
        milestone_id=task.milestone_id,
        task_id=task.id,
        contributor_id=party.user_id,
        contributor_wallet=party.wallet_address,
        source_id=source_id,
        source_revision=revision,
        verification_level=level,
        canonical_jcs=canonical.decode(),
        record_hash="0x" + keccak(canonical).hex(),
        content_hash=content,
        snapshot_ciphertext=encrypt(settings, raw, f"snapshot:{project.id}:{eid}"),
        source_metadata=metadata,
        supersedes_id=supersedes,
    )
    db.add(row)
    db.flush()
    return row


def collect_pull(db, project, binding, github, settings):
    integration = db.get(GithubIntegration, binding.integration_id)
    if not integration or not integration.active or integration.project_id != project.id:
        raise APIError(409, "GITHUB_DISCONNECTED", "This project integration is disconnected.")
    task, party = task_scope(db, project, binding.task_id, binding.contributor_id)
    pull, raw, url = github.pull_request(integration, binding.pull_number)
    identity = db.get(GithubIdentity, party.user_id)
    verified = identity is not None and identity.account_id == pull["user"]["id"]
    source_id = f"repo:{integration.repository_id}:pr:{binding.pull_number}"
    successor = aliased(Evidence)
    heads = db.scalars(
        select(Evidence)
        .where(
            Evidence.project_id == project.id,
            Evidence.task_id == task.id,
            Evidence.contributor_id == party.user_id,
            Evidence.source_id == source_id,
            ~select(successor.id).where(successor.supersedes_id == Evidence.id).exists(),
        )
        .limit(2)
    ).all()
    if len(heads) > 1:
        raise conflict("Evidence supersession history is ambiguous; review its immutable links.")
    previous = heads[0] if heads else None
    return record(
        db,
        project,
        task,
        party,
        raw,
        settings,
        "GITHUB_PR",
        source_id,
        pull["head"]["sha"],
        str(pull["user"]["id"]),
        "SOURCE_VERIFIED" if verified else "RECORDED",
        binding.summary,
        {
            "repositoryId": str(integration.repository_id),
            "pullNumber": str(binding.pull_number),
            "sourceURL": url,
            "headSHA": pull["head"]["sha"],
            "baseSHA": pull["base"]["sha"],
            "mergeSHA": pull.get("merge_commit_sha"),
            "state": pull["state"],
            "mapping": "AUTHENTICATED_ACCOUNT_MATCH" if verified else "ACCOUNT_MAPPING_UNMATCHED",
            "claimLimit": "Account/resource metadata only; not proof of authorship or quality.",
        },
        supersedes=previous.id if previous else None,
    )


def build_tree(rows):
    ordered = sorted(rows, key=lambda r: evidence_leaf(bytes.fromhex(r.record_hash[2:])))
    tree = [b""] * (2 * len(rows) - 1)
    positions = {}
    for index, row in enumerate(ordered):
        pos = len(tree) - 1 - index
        tree[pos] = evidence_leaf(bytes.fromhex(row.record_hash[2:]))
        positions[row.id] = pos
    for index in range(len(tree) - 1 - len(rows), -1, -1):
        left, right = sorted([tree[2 * index + 1], tree[2 * index + 2]])
        tree[index] = keccak(left + right)
    proofs = {}
    for row in rows:
        pos = positions[row.id]
        proof = []
        while pos:
            proof.append(tree[pos - 1 if pos % 2 == 0 else pos + 1])
            pos = (pos - 1) // 2
        proofs[row.id] = ["0x" + p.hex() for p in proof]
    return (
        "0x" + tree[0].hex(),
        {"algorithm": "OZ-StandardMerkleTree-v1", "nodes": ["0x" + n.hex() for n in tree]},
        proofs,
    )


def batch(db, project, user_id, record_ids):
    if len(record_ids) != len(set(record_ids)):
        raise APIError(422, "DUPLICATE_RECORD", "Select each record once.")
    rows = list(
        db.scalars(
            select(Evidence).where(Evidence.id.in_(record_ids), Evidence.project_id == project.id)
        )
    )
    if len(rows) != len(record_ids):
        raise missing()
    first = rows[0]
    for row in rows:
        payload = EvidenceRecord.model_validate_json(row.canonical_jcs)
        if (
            "0x" + keccak(canonical_bytes(payload.model_dump())).hex() != row.record_hash
            or payload.projectId != project.chain_project_id
            or payload.milestoneId != row.milestone_id
            or payload.contributor != row.contributor_wallet
        ):
            raise APIError(
                503, "EVIDENCE_CORRUPT", "The evidence commitment failed integrity verification."
            )
    if any(r.contributor_id != user_id for r in rows):
        raise APIError(403, "FORBIDDEN", "Self-anchor only your own contribution records.")
    if any(
        (r.milestone_id, r.contributor_wallet) != (first.milestone_id, first.contributor_wallet)
        for r in rows
    ):
        raise APIError(
            422, "MIXED_EVIDENCE_SCOPE", "Every batch has one project, milestone and contributor."
        )
    root, tree, proofs = build_tree(rows)
    old = db.scalar(
        select(EvidenceBatch).where(
            EvidenceBatch.project_id == project.id,
            EvidenceBatch.milestone_id == first.milestone_id,
            EvidenceBatch.contributor_wallet == first.contributor_wallet,
            EvidenceBatch.root == root,
        )
    )
    if old:
        return old
    result = EvidenceBatch(
        project_id=project.id,
        milestone_id=first.milestone_id,
        contributor_wallet=first.contributor_wallet,
        root=root,
        tree=tree,
    )
    db.add(result)
    db.flush()
    for row in rows:
        db.add(
            EvidenceProof(
                batch_id=result.id,
                evidence_id=row.id,
                leaf="0x" + evidence_leaf(bytes.fromhex(row.record_hash[2:])).hex(),
                siblings=proofs[row.id],
            )
        )
    db.flush()
    return result


def view(row):
    return {
        "id": row.id,
        "record": json.loads(row.canonical_jcs),
        "canonicalRecord": row.canonical_jcs,
        "recordHash": row.record_hash,
        "contentHash": row.content_hash,
        "source": row.source_metadata,
        "acceptance": "ON_CHAIN_SUBMISSION_FACT_SEPARATE",
    }


def batch_view(db, project, result):
    proofs = list(
        db.scalars(
            select(EvidenceProof)
            .where(EvidenceProof.batch_id == result.id)
            .order_by(EvidenceProof.evidence_id)
        )
    )
    return {
        "id": result.id,
        "projectId": project.chain_project_id,
        "milestoneId": result.milestone_id,
        "contributor": result.contributor_wallet,
        "root": result.root,
        "status": result.status,
        "chainId": project.chain_id,
        "registry": project.evidence_address,
        "registryCodeHash": project.evidence_code_hash,
        "txHash": result.confirmed_tx,
        "blockNumber": result.confirmed_block,
        "blockHash": result.confirmed_block_hash,
        "records": [
            {**view(db.get(Evidence, p.evidence_id)), "leaf": p.leaf, "proof": p.siblings}
            for p in proofs
        ],
    }


def verify_record(row, proof, root):
    parsed = EvidenceRecord.model_validate_json(row.canonical_jcs)
    canonical = canonical_bytes(parsed.model_dump())
    digest = keccak(canonical)
    leaf = evidence_leaf(digest)
    return (
        canonical.decode() == row.canonical_jcs
        and "0x" + digest.hex() == row.record_hash
        and "0x" + leaf.hex() == proof.leaf
        and verify_proof(
            leaf, [bytes.fromhex(p[2:]) for p in proof.siblings], bytes.fromhex(root[2:])
        )
    )


def snapshot_bytes(settings, row):
    raw = decrypt(settings, row.snapshot_ciphertext, f"snapshot:{row.project_id}:{row.id}")
    if "0x" + keccak(raw).hex() != row.content_hash:
        raise APIError(
            503, "SNAPSHOT_DIGEST_MISMATCH", "The private snapshot failed integrity verification."
        )
    return raw
