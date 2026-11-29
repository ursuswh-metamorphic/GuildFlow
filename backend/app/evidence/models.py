from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models import Base


class Evidence(Base):
    __tablename__ = "evidence_records"
    __table_args__ = (
        CheckConstraint(
            "verification_level IN ('RECORDED','SOURCE_VERIFIED')", name="ck_evidence_level"
        ),
        UniqueConstraint(
            "project_id",
            "task_id",
            "contributor_id",
            "source_id",
            "source_revision",
            "content_hash",
            "verification_level",
            name="uq_evidence_source_snapshot",
        ),
        Index(
            "uq_upload_idempotency",
            "contributor_id",
            "source_id",
            unique=True,
            postgresql_where=text("source_id LIKE 'upload:%'"),
        ),
    )
    id: Mapped[str] = mapped_column(String(66), primary_key=True)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    milestone_id: Mapped[str] = mapped_column(String(66))
    task_id: Mapped[UUID] = mapped_column(ForeignKey("tasks.id"))
    contributor_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    contributor_wallet: Mapped[str] = mapped_column(String(42))
    source_id: Mapped[str] = mapped_column(String(256))
    source_revision: Mapped[str] = mapped_column(String(256))
    verification_level: Mapped[str] = mapped_column(String(24))
    canonical_jcs: Mapped[str] = mapped_column(Text)
    record_hash: Mapped[str] = mapped_column(String(66))
    content_hash: Mapped[str] = mapped_column(String(66))
    snapshot_ciphertext: Mapped[bytes] = mapped_column(LargeBinary)
    source_metadata: Mapped[dict] = mapped_column(JSONB)
    supersedes_id: Mapped[str | None] = mapped_column(ForeignKey("evidence_records.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class EvidenceBatch(Base):
    __tablename__ = "evidence_batches"
    __table_args__ = (
        UniqueConstraint("project_id", "milestone_id", "contributor_wallet", "root"),
        CheckConstraint(
            "status IN ('BUILT','CONFIRMED','REORGED')", name="ck_evidence_batch_status"
        ),
        CheckConstraint(
            "status <> 'CONFIRMED' OR (confirmed_tx IS NOT NULL "
            "AND confirmed_block IS NOT NULL AND confirmed_block_hash IS NOT NULL)",
            name="ck_evidence_batch_receipt",
        ),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    milestone_id: Mapped[str] = mapped_column(String(66))
    contributor_wallet: Mapped[str] = mapped_column(String(42))
    root: Mapped[str] = mapped_column(String(66))
    tree: Mapped[dict] = mapped_column(JSONB)
    status: Mapped[str] = mapped_column(String(16), default="BUILT")
    confirmed_tx: Mapped[str | None] = mapped_column(String(66))
    confirmed_block: Mapped[int | None]
    confirmed_block_hash: Mapped[str | None] = mapped_column(String(66))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class EvidenceProof(Base):
    __tablename__ = "evidence_proofs"
    batch_id: Mapped[UUID] = mapped_column(ForeignKey("evidence_batches.id"), primary_key=True)
    evidence_id: Mapped[str] = mapped_column(ForeignKey("evidence_records.id"), primary_key=True)
    leaf: Mapped[str] = mapped_column(String(66))
    siblings: Mapped[list] = mapped_column(JSONB)
