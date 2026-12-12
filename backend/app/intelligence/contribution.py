"""Selected private spans and immutable claimed witnesses; no code execution or egress."""

import json
import re
import time
from datetime import datetime
from typing import Literal
from uuid import UUID

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from pydantic import Field, field_validator, model_validator
from sqlalchemy import select

from app.api.schemas import ApiUUID, Input
from app.core.errors import APIError, conflict, missing
from app.evidence.models import Evidence
from app.evidence.service import snapshot_bytes
from app.intelligence.graph import digest
from app.intelligence.models import FunctionalWitness
from app.protocol.schemas import Bytes32

MAX_SOURCE_BYTES = 256 * 1024
MAX_SELECTED_CHARS = 8000
SENSITIVE = re.compile(
    r"-----BEGIN .*PRIVATE KEY-----|\b(?:gh[pousr]_|github_pat_|gsk_|sk-live-)[A-Za-z0-9_]+"
    r"|\b(?:api[_ -]?key|password|secret|access[_ -]?token)[\"']?\s*[=:]\s*[\"']?[^\s,;\"'}]+"
    r"|\b(?:private[_ -]?key|seed[_ -]?phrase|mnemonic)\b",
    re.IGNORECASE,
)


class SelectedSpan(Input):
    evidenceId: Bytes32
    contentHash: Bytes32
    sourceRevision: str = Field(min_length=1, max_length=256)
    start: int = Field(ge=0, le=MAX_SOURCE_BYTES)
    end: int = Field(gt=0, le=MAX_SOURCE_BYTES)

    @model_validator(mode="after")
    def bounded(self):
        if not 0 < self.end - self.start <= MAX_SELECTED_CHARS:
            raise ValueError("Select one bounded nonempty source span")
        return self


class WitnessCreate(Input):
    obligationId: str = Field(min_length=1, max_length=180)
    agreementVersion: str = Field(pattern=r"^[1-9][0-9]{0,77}$")
    evidenceId: Bytes32
    contentHash: Bytes32
    sourceRevision: str = Field(min_length=1, max_length=256)
    artifactHash: Bytes32
    environmentId: str = Field(min_length=1, max_length=160)
    testIds: list[str] = Field(min_length=1, max_length=20)
    result: Literal["PASS", "FAIL", "INCOMPLETE"]
    exitCode: int = Field(ge=0, le=255)
    startedAt: datetime
    finishedAt: datetime
    summary: str = Field(min_length=1, max_length=2000)

    @field_validator("startedAt", "finishedAt", mode="before")
    @classmethod
    def json_timestamp(cls, value):
        if isinstance(value, str) and len(value) <= 40:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value

    @model_validator(mode="after")
    def coherent(self):
        if (
            self.startedAt.tzinfo is None
            or self.finishedAt.tzinfo is None
            or self.finishedAt < self.startedAt
            or (self.finishedAt - self.startedAt).total_seconds() > 86400
            or (self.result == "PASS" and self.exitCode != 0)
            or len(set(self.testIds)) != len(self.testIds)
            or any(not 1 <= len(item) <= 160 for item in self.testIds)
        ):
            raise ValueError("Witness execution metadata is inconsistent")
        ensure_safe(self.model_dump_json())
        return self


class WitnessReview(Input):
    witnessId: ApiUUID
    decision: Literal["CORROBORATES", "CHALLENGES", "INSUFFICIENT"]
    note: str = Field(min_length=1, max_length=2000)

    @model_validator(mode="after")
    def safe_note(self):
        ensure_safe(self.note)
        return self


class WitnessView(Input):
    id: UUID
    projectId: UUID
    createdBy: UUID
    createdAt: str
    reportHash: str
    report: dict
    trust: Literal["USER_REPORTED_NOT_ATTESTED", "AUTHENTICATED_EXECUTION_RECORD"] = (
        "USER_REPORTED_NOT_ATTESTED"
    )
    humanAcceptance: Literal[False] = False
    financialAuthority: Literal[False] = False


class WitnessAttestation(WitnessCreate):
    projectId: ApiUUID
    issuerId: str = Field(pattern=r"^[a-z0-9-]{1,64}$")
    runId: str = Field(pattern=r"^[a-zA-Z0-9._-]{1,128}$")
    criterionHash: str = Field(pattern=r"^[a-f0-9]{64}$")
    expiresAt: int = Field(gt=0)
    attestationSignature: str = Field(pattern=r"^[a-f0-9]{128}$")


def verify_attestation(payload, criterion_text, settings, *, historical=False):
    import hashlib

    public = settings.functional_verification_public_keys.get(payload.issuerId)
    if not public:
        raise APIError(403, "UNTRUSTED_WITNESS_ISSUER", "This execution issuer is not configured.")
    now = int(time.time())
    if (
        (not historical and not now < payload.expiresAt <= now + 3600)
        or payload.finishedAt.timestamp() > now + 60
        or payload.criterionHash != hashlib.sha256(criterion_text.encode()).hexdigest()
    ):
        raise conflict("Execution attestation is expired or maps a different criterion.")
    report = payload.model_dump(mode="json", exclude={"attestationSignature"})
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public)).verify(
            bytes.fromhex(payload.attestationSignature),
            b"GuildFlow/FunctionalWitness/v1\n" + digest(report).encode(),
        )
    except (ValueError, InvalidSignature):
        raise APIError(
            422, "INVALID_WITNESS_ATTESTATION", "Execution attestation signature is invalid."
        ) from None
    return report


def ensure_safe(text):
    if SENSITIVE.search(text):
        raise ValueError("Selected content may contain sensitive data; select a different span")


def selected_source(db, project_id, settings, span):
    record = db.get(Evidence, span.evidenceId)
    if not record or record.project_id != project_id:
        raise missing()
    if record.content_hash != span.contentHash or record.source_revision != span.sourceRevision:
        raise conflict("Source hash or revision changed.")
    raw = snapshot_bytes(settings, record)
    if len(raw) > MAX_SOURCE_BYTES:
        raise conflict("Select an evidence snapshot of at most 256 KiB.")
    try:
        text = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        raise conflict("Only UTF-8 text snapshots support selected-content review.") from None
    if span.end > len(text):
        raise conflict("Selected Unicode source span is outside this snapshot.")
    excerpt = text[span.start : span.end]
    try:
        ensure_safe(excerpt)
    except ValueError:
        raise APIError(
            422, "SENSITIVE_CONTENT_BLOCKED", "Select a span without sensitive data."
        ) from None
    return {
        "id": f"evidence:{record.id}:span:{span.start}:{span.end}",
        "evidenceId": record.id,
        "kind": "SELECTED_PRIVATE_CONTENT",
        "trust": record.verification_level,
        "contentHash": record.content_hash,
        "sourceRevision": record.source_revision,
        "sourceStart": span.start,
        "sourceEnd": span.end,
        "text": excerpt,
    }


def witness_view(row):
    return WitnessView(
        id=row.id,
        projectId=row.project_id,
        createdBy=row.created_by,
        createdAt=row.created_at.isoformat(),
        reportHash=row.report_hash,
        report=row.report,
        trust="AUTHENTICATED_EXECUTION_RECORD"
        if row.report.get("attestationVerified") is True
        else "USER_REPORTED_NOT_ATTESTED",
    )


def selected_witnesses(db, project_id, selection, version, criterion_text, settings):
    sources = []
    for witness_id in sorted(selection.witnessIds, key=str):
        row = db.get(FunctionalWitness, witness_id)
        if not row or row.project_id != project_id:
            raise missing()
        report = row.report
        if row.report_hash != digest(report):
            raise conflict("Witness integrity changed.")
        if (
            report.get("agreementVersion") != version
            or report.get("obligationId") != selection.obligationId
            or report.get("evidenceId") not in selection.evidenceIds
            or report.get("kind") == "HUMAN_REVIEW"
        ):
            raise conflict("Select a report for the exact current criterion and evidence.")
        record = db.get(Evidence, report["evidenceId"])
        if (
            not record
            or record.project_id != project_id
            or record.content_hash != report["contentHash"]
            or record.source_revision != report["sourceRevision"]
        ):
            raise conflict("Witness revision does not match immutable evidence.")
        if report.get("attestationVerified") is True:
            parsed = WitnessAttestation.model_validate_json(
                json.dumps(
                    {k: v for k, v in report.items() if k not in {"kind", "attestationVerified"}}
                )
            )
            try:
                verify_attestation(parsed, criterion_text, settings, historical=True)
            except APIError:
                raise conflict("Witness issuer trust or exact criterion changed.") from None
        sources.append(
            {
                "id": "witness:" + str(row.id),
                "evidenceId": report["evidenceId"],
                "kind": "FUNCTIONAL_WITNESS",
                "trust": witness_view(row).trust,
                "text": json.dumps(
                    {k: v for k, v in report.items() if k != "attestationSignature"}, sort_keys=True
                ),
            }
        )
    return sources


def create_witness(db, project, identity, payload, matrix, settings=None):
    if project.status == "ARCHIVED":
        raise conflict("Archived projects cannot record new witnesses.")
    criterion = next((r for r in matrix.rows if r.obligationId == payload.obligationId), None)
    if not criterion or criterion.agreementVersion != payload.agreementVersion:
        raise conflict("Review the current signed criterion.")
    available = {e.id for e in criterion.evidence if e.integrity == "VERIFIED_SNAPSHOT_AND_RECORD"}
    record = db.get(Evidence, payload.evidenceId)
    if (
        payload.evidenceId not in available
        or record is None
        or record.project_id != project.id
        or record.content_hash != payload.contentHash
        or record.source_revision != payload.sourceRevision
        or payload.artifactHash != record.content_hash
    ):
        raise conflict("Witness must reference the exact verified snapshot/revision.")
    if (
        len(
            list(
                db.scalars(
                    select(FunctionalWitness.id)
                    .where(FunctionalWitness.project_id == project.id)
                    .limit(100)
                )
            )
        )
        >= 100
    ):
        raise conflict("Witness quota reached.")
    report = {**payload.model_dump(mode="json"), "kind": "TEST_REPORT"}
    if isinstance(payload, WitnessAttestation):
        if payload.projectId != project.id:
            raise conflict("Execution attestation belongs to another project.")
        if settings is None:
            raise conflict("An execution trust configuration is required.")
        verify_attestation(payload, criterion.acceptanceCriterion, settings)
        report["attestationVerified"] = True
        # One issuer/run identity cannot be rebound to another revision/project.
        previous = db.scalar(
            select(FunctionalWitness)
            .where(
                FunctionalWitness.report["issuerId"].astext == payload.issuerId,
                FunctionalWitness.report["runId"].astext == payload.runId,
            )
            .limit(1)
        )
        if previous and previous.report != report:
            raise conflict("Execution issuer/run ID already belongs to another immutable report.")
    fingerprint = digest(report)
    existing = db.scalar(
        select(FunctionalWitness).where(
            FunctionalWitness.project_id == project.id,
            FunctionalWitness.created_by == identity.user.id,
            FunctionalWitness.report_hash == fingerprint,
        )
    )
    if existing:
        return witness_view(existing)
    row = FunctionalWitness(
        project_id=project.id, created_by=identity.user.id, report=report, report_hash=fingerprint
    )
    db.add(row)
    db.flush()
    return witness_view(row)
