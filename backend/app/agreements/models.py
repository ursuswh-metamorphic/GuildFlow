from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models import Base


class AgreementCandidate(Base):
    __tablename__ = "agreements"
    __table_args__ = (
        Index(
            "uq_agreement_live_project",
            "project_id",
            unique=True,
            postgresql_where=text("status IN ('SIGNING','SUBMITTED')"),
        ),
        Index(
            "uq_agreement_live_version",
            "project_id",
            "version",
            unique=True,
            postgresql_where=text("status IN ('SIGNING','SUBMITTED')"),
        ),
        Index(
            "uq_agreement_activated_version",
            "project_id",
            "version",
            unique=True,
            postgresql_where=text("status IN ('ACTIVE','SUPERSEDED')"),
        ),
        CheckConstraint(
            "status IN ('SIGNING','SUBMITTED','ACTIVE','SUPERSEDED','STALE')",
            name="ck_agreement_status",
        ),
        CheckConstraint("version > 0 AND sign_deadline > 0", name="ck_agreement_numbers"),
        CheckConstraint(
            "status NOT IN ('ACTIVE','SUPERSEDED') OR "
            "(confirmed_tx IS NOT NULL AND confirmed_block IS NOT NULL "
            "AND confirmed_block_hash IS NOT NULL)",
            name="ck_agreement_confirmation",
        ),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    proposal_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("proposals.id", name="fk_agreement_proposal")
    )
    version: Mapped[Decimal] = mapped_column(Numeric(78, 0))
    prev_hash: Mapped[str] = mapped_column(String(66))
    manifest_jcs: Mapped[str] = mapped_column(Text)
    manifest_hash: Mapped[str] = mapped_column(String(66))
    terms_root: Mapped[str] = mapped_column(String(66))
    parties_hash: Mapped[str] = mapped_column(String(66))
    typed_digest: Mapped[str] = mapped_column(String(66))
    typed_data: Mapped[dict] = mapped_column(JSONB)
    parties_snapshot: Mapped[list] = mapped_column(JSONB)
    sign_deadline: Mapped[Decimal] = mapped_column(Numeric(78, 0))
    status: Mapped[str] = mapped_column(String(16), default="SIGNING")
    confirmed_tx: Mapped[str | None] = mapped_column(String(66))
    confirmed_block: Mapped[int | None] = mapped_column(Integer)
    confirmed_block_hash: Mapped[str | None] = mapped_column(String(66))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AgreementTerm(Base):
    __tablename__ = "agreement_terms"
    agreement_id: Mapped[UUID] = mapped_column(ForeignKey("agreements.id"), primary_key=True)
    milestone_id: Mapped[str] = mapped_column(String(66), primary_key=True)
    leaf_hash: Mapped[str] = mapped_column(String(66))
    proof: Mapped[list] = mapped_column(JSONB)
    encoded_terms: Mapped[list] = mapped_column(JSONB)


class AgreementSignature(Base):
    __tablename__ = "signatures"
    __table_args__ = (
        UniqueConstraint("agreement_id", "signer_address", name="uq_candidate_signer"),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    agreement_id: Mapped[UUID] = mapped_column(ForeignKey("agreements.id"), index=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    signer_address: Mapped[str] = mapped_column(String(42))
    typed_digest: Mapped[str] = mapped_column(String(66))
    signature: Mapped[str] = mapped_column(String(132))
    signed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
