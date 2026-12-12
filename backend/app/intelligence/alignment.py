"""Versioned evidence review. Integrity/provenance are not semantic acceptance.

The read-only matrix sends no snapshots to a provider. The optional pure analysis
adapter requires explicitly selected sources and a caller-authorized provider;
it is not wired into an automatic job or any financial/governance operation.
"""

import json
from typing import Literal

from eth_hash.auto import keccak
from pydantic import Field
from sqlalchemy import select

from app.agreements.models import AgreementCandidate
from app.api.schemas import Input
from app.core.errors import conflict
from app.evidence.models import Evidence
from app.evidence.service import snapshot_bytes
from app.intelligence.context import ProjectContextAssembler
from app.intelligence.policy import AgentPolicyBoundary, PolicyViolation
from app.intelligence.schemas import Citation
from app.protocol.hashing import canonical_bytes
from app.protocol.schemas import Bytes32, EvidenceRecord

AlignmentLabel = Literal[
    "SUPPORTS", "PARTIALLY_SUPPORTS", "DOES_NOT_SUPPORT", "CONTRADICTS", "INSUFFICIENT_EVIDENCE"
]


class AlignmentFinding(Input):
    projectId: str | None = Field(default=None, max_length=64)
    obligationId: str = Field(min_length=1, max_length=180)
    agreementVersion: str = Field(pattern=r"^(0|[1-9][0-9]{0,77})$")
    acceptanceCriterion: str = Field(min_length=1, max_length=32000)
    judgement: AlignmentLabel
    evidenceReferences: list[Bytes32] = Field(max_length=20)
    citations: list[Citation] = Field(max_length=8)
    contradictoryEvidence: list[Citation] = Field(max_length=8)
    missingEvidence: list[str] = Field(max_length=10)
    uncertainty: list[str] = Field(max_length=10)
    recommendedHumanReview: str = Field(min_length=1, max_length=2000)


class AlignmentOutput(Input):
    findings: list[AlignmentFinding] = Field(max_length=100)


class MatrixEvidence(Input):
    id: Bytes32
    sourceAuthentication: Literal["RECORDED", "SOURCE_VERIFIED"]
    integrity: Literal["VERIFIED_SNAPSHOT_AND_RECORD", "UNAVAILABLE", "MISMATCH"]
    recordHash: Bytes32
    contentHash: Bytes32
    sourceRevision: str
    semanticAlignment: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"
    functionalVerification: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"
    humanAcceptance: Literal["CHECK_SEPARATE_SETTLEMENT"] = "CHECK_SEPARATE_SETTLEMENT"


class EvidenceMatrixRow(Input):
    obligationId: str
    agreementVersion: str
    milestoneId: Bytes32
    acceptanceCriterion: str
    evidence: list[MatrixEvidence]
    finding: AlignmentFinding | None = None
    reviewRequired: Literal[True] = True


class EvidenceMatrix(Input):
    contextHash: str
    agreementVersion: str
    rows: list[EvidenceMatrixRow]
    privateBytesShared: Literal[False] = False
    providerRequests: Literal[0] = 0
    financialAuthority: Literal[False] = False


def evidence_matrix(db, project_id, identity, registry, settings):
    context, fingerprint = ProjectContextAssembler().assemble(db, project_id, identity, registry)
    signed = db.scalar(
        select(AgreementCandidate).where(
            AgreementCandidate.project_id == project_id,
            AgreementCandidate.version == int(context["baseVersion"]),
            AgreementCandidate.status == "ACTIVE",
        )
    )
    if not signed:
        return EvidenceMatrix(
            contextHash=fingerprint, agreementVersion=context["baseVersion"], rows=[]
        )
    if signed.manifest_hash != context["manifestHash"]:
        raise conflict("The signed criterion version changed; refresh the project.")
    manifest = json.loads(signed.manifest_jcs)
    records = list(db.scalars(select(Evidence).where(Evidence.project_id == project_id).limit(101)))
    if len(records) > 100:
        raise conflict("Select a bounded evidence snapshot before reviewing this project.")
    rows = []
    for milestone in manifest["milestones"]:
        observations = []
        for record in records:
            if record.milestone_id != milestone["milestoneId"]:
                continue
            integrity = "MISMATCH"
            try:
                parsed = EvidenceRecord.model_validate_json(record.canonical_jcs)
                canonical = canonical_bytes(parsed.model_dump())
                valid = (
                    canonical.decode() == record.canonical_jcs
                    and "0x" + keccak(canonical).hex() == record.record_hash
                    and parsed.projectId == manifest["projectId"]
                    and parsed.milestoneId == record.milestone_id
                    and parsed.evidenceId == record.id
                    and parsed.contentHash == record.content_hash
                    and parsed.verificationLevel == record.verification_level
                )
                integrity = "MISMATCH"
                if valid:
                    integrity = "UNAVAILABLE"
                    snapshot_bytes(settings, record)  # verified locally; never returned/shared
                    integrity = "VERIFIED_SNAPSHOT_AND_RECORD"
            except Exception:
                # Missing key/storage and mismatch are not evidence of completion.
                pass
            observations.append(
                MatrixEvidence(
                    id=record.id,
                    sourceAuthentication=record.verification_level,
                    integrity=integrity,
                    recordHash=record.record_hash,
                    contentHash=record.content_hash,
                    sourceRevision=record.source_revision,
                )
            )
        rows.append(
            EvidenceMatrixRow(
                obligationId=f"agreement:{signed.id}:milestone:{milestone['milestoneId']}",
                agreementVersion=context["baseVersion"],
                milestoneId=milestone["milestoneId"],
                acceptanceCriterion=milestone["acceptanceCriteria"],
                evidence=observations,
            )
        )
    return EvidenceMatrix(
        contextHash=fingerprint, agreementVersion=context["baseVersion"], rows=rows
    )


def validate_alignment(output: AlignmentOutput, context: dict):
    obligations = {row["obligationId"]: row for row in context["obligations"]}
    sources = {source["id"]: source for source in context["sources"]}
    seen = set()
    for finding in output.findings:
        if finding.projectId is not None and finding.projectId != context.get("projectId"):
            raise PolicyViolation("FOREIGN_ALIGNMENT_PROJECT")
        AgentPolicyBoundary.advisory_text(
            [finding.recommendedHumanReview, *finding.uncertainty, *finding.missingEvidence]
        )
        obligation = obligations.get(finding.obligationId)
        if finding.obligationId in seen or obligation is None:
            raise PolicyViolation("UNKNOWN_OR_DUPLICATE_ALIGNMENT_OBLIGATION")
        seen.add(finding.obligationId)
        if (
            finding.agreementVersion != context["baseVersion"]
            or finding.acceptanceCriterion != obligation["acceptanceCriterion"]
        ):
            raise PolicyViolation("STALE_OR_SUBSTITUTED_ALIGNMENT_CRITERION")
        allowed = set(obligation["evidenceIds"])
        if not set(finding.evidenceReferences) <= allowed:
            raise PolicyViolation("FOREIGN_ALIGNMENT_EVIDENCE")
        for citation in [*finding.citations, *finding.contradictoryEvidence]:
            source = AgentPolicyBoundary.citation(citation, sources)
            if source.get("evidenceId") not in set(finding.evidenceReferences):
                raise PolicyViolation("FOREIGN_ALIGNMENT_EVIDENCE")
        if finding.judgement != "INSUFFICIENT_EVIDENCE" and (
            not finding.evidenceReferences or not finding.citations
        ):
            raise PolicyViolation("ALIGNMENT_SUPPORT_REQUIRES_SHARED_EVIDENCE")
        if finding.judgement == "CONTRADICTS" and not finding.contradictoryEvidence:
            raise PolicyViolation("CONTRADICTION_REQUIRES_EXACT_EVIDENCE")
    if seen != obligations.keys():
        raise PolicyViolation("INCOMPLETE_ALIGNMENT_COVERAGE")


def assess_alignment(context: dict, provider) -> AlignmentOutput:
    """Pure explicitly invoked adapter. Does not acquire private data or accept work."""
    if not 1 <= len(context["obligations"]) <= 8 or len(context["sources"]) > 20:
        raise PolicyViolation("ALIGNMENT_CONTEXT_LIMIT")
    output = provider.complete("align", {"context": context}, AlignmentOutput)
    validate_alignment(output, context)
    return output
