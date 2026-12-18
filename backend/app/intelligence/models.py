from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models import Base


class NegotiationIssue(Base):
    __tablename__ = "ai_issues"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    title: Mapped[str] = mapped_column(String(160))
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class DiscussionEvent(Base):
    __tablename__ = "ai_discussion_events"
    __table_args__ = (UniqueConstraint("project_id", "sequence"),)
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    sequence: Mapped[int] = mapped_column(Integer)
    issue_id: Mapped[UUID | None] = mapped_column(ForeignKey("ai_issues.id"))
    participant_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    base_version: Mapped[str] = mapped_column(String(78))
    source_link: Mapped[dict | None] = mapped_column(JSONB(none_as_null=True))
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AnalysisJob(Base):
    __tablename__ = "ai_analysis_jobs"
    __table_args__ = (UniqueConstraint("project_id", "created_by", "request_hash"),)
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    issue_id: Mapped[UUID] = mapped_column(ForeignKey("ai_issues.id"))
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    session_id: Mapped[UUID] = mapped_column(ForeignKey("sessions.id"))
    sequence: Mapped[int] = mapped_column(Integer)
    base_version: Mapped[str] = mapped_column(String(78))
    request_hash: Mapped[str] = mapped_column(String(64))
    context_hash: Mapped[str] = mapped_column(String(64))
    context: Mapped[dict] = mapped_column(JSONB)
    graph: Mapped[dict] = mapped_column(JSONB)
    status: Mapped[str] = mapped_column(String(24), default="QUEUED")
    model: Mapped[str | None] = mapped_column(String(160))
    prompt_version: Mapped[str] = mapped_column(String(80))
    result: Mapped[dict | None] = mapped_column(JSONB)
    stage_results: Mapped[dict] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb")
    )
    error_code: Mapped[str | None] = mapped_column(String(64))
    trace: Mapped[dict] = mapped_column(JSONB, default=dict)
    lease_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ParticipantPreference(Base):
    __tablename__ = "ai_preferences"
    analysis_id: Mapped[UUID] = mapped_column(ForeignKey("ai_analysis_jobs.id"), primary_key=True)
    option_id: Mapped[str] = mapped_column(String(2), primary_key=True)
    participant_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), primary_key=True)
    decision: Mapped[str] = mapped_column(String(16))
    note: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ProposalReview(Base):
    __tablename__ = "ai_proposal_reviews"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    analysis_id: Mapped[UUID] = mapped_column(ForeignKey("ai_analysis_jobs.id"), index=True)
    participant_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    decision: Mapped[str] = mapped_column(String(12))
    payload: Mapped[dict | None] = mapped_column(JSONB)
    proposal_id: Mapped[UUID | None] = mapped_column(ForeignKey("proposals.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AlignmentJob(Base):
    """Consent-bound review; selection is IDs/spans, results may retain consented quotes."""

    __tablename__ = "ai_alignment_jobs"
    __table_args__ = (UniqueConstraint("project_id", "created_by", "request_hash"),)
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    session_id: Mapped[UUID] = mapped_column(ForeignKey("sessions.id"))
    request_hash: Mapped[str] = mapped_column(String(64))
    context_hash: Mapped[str] = mapped_column(String(64))
    selection: Mapped[dict] = mapped_column(JSONB)
    base_version: Mapped[str] = mapped_column(String(78))
    model: Mapped[str] = mapped_column(String(160))
    provider_id: Mapped[str] = mapped_column(String(64))
    prompt_version: Mapped[str] = mapped_column(String(80))
    status: Mapped[str] = mapped_column(String(24), default="QUEUED")
    result: Mapped[dict | None] = mapped_column(JSONB)
    error_code: Mapped[str | None] = mapped_column(String(64))
    trace: Mapped[dict] = mapped_column(JSONB, default=dict)
    lease_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class FunctionalWitness(Base):
    __tablename__ = "functional_witnesses"
    __table_args__ = (
        UniqueConstraint("project_id", "created_by", "report_hash"),
        Index(
            "uq_witness_issuer_run",
            text("(report->>'issuerId')"),
            text("(report->>'runId')"),
            unique=True,
            postgresql_where=text("report->>'attestationVerified'='true'"),
        ),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    report_hash: Mapped[str] = mapped_column(String(64))
    report: Mapped[dict] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class PreferenceObservation(Base):
    __tablename__ = "ai_preference_observations"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    analysis_id: Mapped[UUID] = mapped_column(ForeignKey("ai_analysis_jobs.id"), index=True)
    participant_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    option_id: Mapped[str] = mapped_column(String(2))
    decision: Mapped[str] = mapped_column(String(16))
    note: Mapped[str] = mapped_column(Text)
    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
