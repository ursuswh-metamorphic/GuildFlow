"""Explicit one-call metadata assessments. No raw disclosure or settlement authority."""

import json
from datetime import UTC, datetime, timedelta
from typing import Literal
from uuid import UUID

from pydantic import Field, model_validator
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.schemas import ApiUUID, Input
from app.core.errors import APIError, conflict
from app.evidence.models import Evidence
from app.intelligence.alignment import AlignmentOutput, assess_alignment, evidence_matrix
from app.intelligence.contribution import SelectedSpan, selected_source, selected_witnesses
from app.intelligence.graph import digest
from app.intelligence.models import AlignmentJob, AnalysisJob
from app.intelligence.policy import PolicyViolation
from app.intelligence.provider import PROMPT_VERSION, ProviderUnavailable, StructuredProvider
from app.intelligence.service import job_actor
from app.projects.access import project_access
from app.protocol.schemas import Bytes32, EvidenceRecord


class AssessmentSelection(Input):
    obligationId: str = Field(min_length=1, max_length=180)
    evidenceIds: list[Bytes32] = Field(min_length=1, max_length=8)
    selectedSpans: list[SelectedSpan] = Field(default_factory=list, max_length=8)
    witnessIds: list[ApiUUID] = Field(default_factory=list, max_length=8)

    @model_validator(mode="after")
    def unique_sources(self):
        if len(set(self.evidenceIds)) != len(self.evidenceIds):
            raise ValueError("Select each evidence record once")
        if len(set(self.witnessIds)) != len(self.witnessIds):
            raise ValueError("Select each witness once")
        if sum(span.end - span.start for span in self.selectedSpans) > 8000 or any(
            span.evidenceId not in self.evidenceIds for span in self.selectedSpans
        ):
            raise ValueError("Select at most 8000 characters from selected evidence")
        return self


class AssessmentConsent(AssessmentSelection):
    previewHash: str = Field(pattern=r"^[a-f0-9]{64}$")
    shareReviewedMetadata: Literal[True]
    shareSelectedContent: bool = False

    @model_validator(mode="after")
    def content_consent(self):
        if (self.selectedSpans or self.witnessIds) and not self.shareSelectedContent:
            raise ValueError("Explicit selected-content disclosure consent required")
        return self


class AssessmentPreview(Input):
    projectId: UUID
    previewHash: str
    agreementVersion: str
    providerEndpoint: str | None
    model: str | None
    promptVersion: str
    payload: dict
    acceptanceCriterion: str
    metadata: list["DisclosureMetadata"]
    maximumProviderRequests: Literal[1] = 1
    privateBytesShared: bool = False
    selectedSources: list[dict] = Field(default_factory=list)
    financialAuthority: Literal[False] = False


class DisclosureMetadata(Input):
    evidenceId: Bytes32
    summary: str
    recordHash: Bytes32
    sourceId: str
    sourceRevision: str
    sourceAuthentication: Literal["RECORDED", "SOURCE_VERIFIED"]


class AssessmentView(Input):
    id: UUID
    projectId: UUID
    status: Literal["QUEUED", "RUNNING", "SUCCEEDED", "FAILED", "STALE", "CANCELLED"]
    freshness: Literal["CURRENT", "STALE", "UNAVAILABLE", "INCOMPLETE"]
    agreementVersion: str
    obligationId: str
    evidenceIds: list[Bytes32]
    selectedSpans: list[SelectedSpan] = Field(default_factory=list)
    witnessIds: list[ApiUUID] = Field(default_factory=list)
    createdBy: UUID
    createdAt: str
    model: str
    promptVersion: str
    result: AlignmentOutput | None
    errorCode: str | None
    trace: dict
    financialAuthority: Literal[False] = False
    functionalVerification: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"
    humanAcceptance: Literal["CHECK_SEPARATE_SETTLEMENT"] = "CHECK_SEPARATE_SETTLEMENT"


def daily_jobs(db, user_id, now=None):
    """One shared budget; selecting a different analysis route cannot evade it."""
    since = (now or datetime.now(UTC)) - timedelta(days=1)
    return sum(
        db.scalar(
            select(func.count())
            .select_from(model)
            .where(model.created_by == user_id, model.created_at > since)
        )
        or 0
        for model in [AnalysisJob, AlignmentJob]
    )


def preview(db, project_id, identity, registry, settings, selection):
    project = project_access(db, project_id, identity)
    if project.status == "ARCHIVED":
        raise conflict("Archived projects cannot disclose evidence metadata.")
    matrix = evidence_matrix(db, project_id, identity, registry, settings)
    row = next((r for r in matrix.rows if r.obligationId == selection.obligationId), None)
    if row is None:
        raise conflict("Select a current signed criterion.")
    available = {e.id: e for e in row.evidence}
    sources, metadata = [], []
    for evidence_id in sorted(selection.evidenceIds):
        observation = available.get(evidence_id)
        if not observation or observation.integrity != "VERIFIED_SNAPSHOT_AND_RECORD":
            raise conflict("Selected evidence is foreign, unavailable or invalid.")
        record = db.get(Evidence, evidence_id)
        canonical = EvidenceRecord.model_validate_json(record.canonical_jcs)
        metadata.append(
            DisclosureMetadata(
                evidenceId=record.id,
                summary=canonical.summary,
                recordHash=record.record_hash,
                sourceId=record.source_id,
                sourceRevision=record.source_revision,
                sourceAuthentication=record.verification_level,
            )
        )
        # Only the already-recorded summary, hashes and provenance. Never decrypt
        # snapshot bytes into the outgoing context, fetch GitHub or bypass a grant.
        sources.append(
            {
                "id": "evidence:" + record.id,
                "evidenceId": record.id,
                "kind": "EVIDENCE_METADATA",
                "trust": record.verification_level,
                "text": json.dumps(
                    {
                        "summary": canonical.summary,
                        "recordHash": record.record_hash,
                        "sourceId": record.source_id,
                        "sourceRevision": record.source_revision,
                        "limitation": (
                            "Recorded metadata only; private snapshot and functional tests withheld"
                        ),
                    },
                    ensure_ascii=False,
                    sort_keys=True,
                ),
            }
        )
    payload = {
        "baseVersion": matrix.agreementVersion,
        "obligations": [
            {
                "obligationId": row.obligationId,
                "acceptanceCriterion": row.acceptanceCriterion,
                "evidenceIds": sorted(selection.evidenceIds),
            }
        ],
        "sources": sources,
    }
    selected = [selected_source(db, project_id, settings, span) for span in selection.selectedSpans]
    selected.extend(
        selected_witnesses(
            db, project_id, selection, matrix.agreementVersion, row.acceptanceCriterion, settings
        )
    )
    if len({source["id"] for source in selected}) != len(selected):
        raise conflict("Select each source span once.")
    # Once content is selected, send only exact reviewed spans/witnesses plus the
    # signed criterion. Metadata remains visible locally but is not amplified.
    if selected:
        payload["sources"] = selected
    fingerprint = digest(
        {
            "payload": payload,
            "projectContext": matrix.contextHash,
            "provider": settings.ai_endpoint,
            "model": settings.ai_model,
            "prompt": PROMPT_VERSION,
        }
    )
    return AssessmentPreview(
        projectId=project_id,
        previewHash=fingerprint,
        agreementVersion=matrix.agreementVersion,
        providerEndpoint=settings.ai_endpoint,
        model=settings.ai_model,
        promptVersion=PROMPT_VERSION,
        payload=payload,
        acceptanceCriterion=row.acceptanceCriterion,
        metadata=metadata,
        privateBytesShared=bool(selected),
        selectedSources=selected,
    )


def current_preview(db, row, identity, registry, settings):
    reviewed = preview(
        db,
        row.project_id,
        identity,
        registry,
        settings,
        AssessmentSelection.model_validate(row.selection),
    )
    if reviewed.previewHash != row.context_hash:
        raise conflict("Assessment is stale; review the current selected metadata.")
    return reviewed


def view(db, row, identity, registry, settings):
    project_access(db, row.project_id, identity)
    freshness = "INCOMPLETE"
    if row.status == "SUCCEEDED":
        try:
            current_preview(db, row, identity, registry, settings)
            freshness = "CURRENT"
        except APIError as exc:
            if exc.status not in {409, 503}:
                raise
            freshness = "STALE" if exc.status == 409 else "UNAVAILABLE"
    return AssessmentView(
        id=row.id,
        projectId=row.project_id,
        status=row.status,
        freshness=freshness,
        agreementVersion=row.base_version,
        **row.selection,
        createdBy=row.created_by,
        createdAt=row.created_at.isoformat(),
        model=row.model,
        promptVersion=row.prompt_version,
        result=row.result,
        errorCode=row.error_code,
        trace=row.trace,
    )


def process_one(engine, settings, registry, provider_factory=None):
    """At most one original provider call. Lease expiry fails, never retries."""
    now = datetime.now(UTC)
    with Session(engine) as db, db.begin():
        expired = list(
            db.scalars(
                select(AlignmentJob)
                .where(AlignmentJob.status == "RUNNING", AlignmentJob.lease_until < now)
                .with_for_update(skip_locked=True)
                .limit(10)
            )
        )
        for item in expired:
            item.status, item.error_code = "FAILED", "WORKER_LEASE_EXPIRED"
        row = db.scalar(
            select(AlignmentJob)
            .where(AlignmentJob.status == "QUEUED")
            .order_by(AlignmentJob.created_at, AlignmentJob.id)
            .with_for_update(skip_locked=True)
            .limit(1)
        )
        if row is None:
            return bool(expired)
        row.status, row.lease_until = "RUNNING", now + timedelta(minutes=4)
        job_id = row.id
    provider = (
        provider_factory() if provider_factory else StructuredProvider(settings, max_requests=1)
    )
    result, error = None, None

    def authorize():
        with Session(engine) as db, db.begin():
            row = db.get(AlignmentJob, job_id)
            if row.status != "RUNNING" or row.lease_until <= datetime.now(UTC):
                raise PolicyViolation("ASSESSMENT_LEASE_EXPIRED")
            if not settings.ai_enabled or row.provider_id != digest(
                {"endpoint": settings.ai_endpoint}
            ):
                raise PolicyViolation("PROVIDER_CONFIGURATION_CHANGED")
            return current_preview(db, row, job_actor(db, row), registry, settings)

    try:
        reviewed = authorize()
        if isinstance(provider, StructuredProvider):
            provider.before_request = authorize  # recheck after provider pacing
        result = assess_alignment(reviewed.payload, provider).model_dump()
        for finding in result["findings"]:
            finding["projectId"] = str(
                reviewed.projectId
            )  # trusted server annotation, never model authority
        authorize()  # never expose current success after access/context changed mid-call
    except (PolicyViolation, ProviderUnavailable) as exc:
        error = str(exc)
    except APIError:
        error = "CONTEXT_STALE_OR_UNAUTHORIZED"
    except Exception:
        error = "ASSESSMENT_FAILED"
    with Session(engine) as db, db.begin():
        row = db.scalar(select(AlignmentJob).where(AlignmentJob.id == job_id).with_for_update())
        if row.status != "RUNNING":
            return True
        row.status = (
            "SUCCEEDED"
            if error is None
            else "STALE"
            if error == "CONTEXT_STALE_OR_UNAUTHORIZED"
            else "FAILED"
        )
        row.result, row.error_code, row.trace = (
            result if error is None else None,
            error,
            {**row.trace, **provider.trace},
        )
    return True
