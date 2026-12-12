from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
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


class TransactionIntent(Base):
    __tablename__ = "tx_intents"
    __table_args__ = (UniqueConstraint("actor_id", "action", "idempotency_key"),)
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    actor_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str] = mapped_column(String(24))
    idempotency_key: Mapped[str] = mapped_column(String(128))
    payload_hash: Mapped[str] = mapped_column(String(66))
    request: Mapped[dict] = mapped_column(JSONB)
    transaction: Mapped[dict] = mapped_column(JSONB)
    status: Mapped[str] = mapped_column(String(16), default="PREPARED")
    tx_hash: Mapped[str | None] = mapped_column(String(66))
    confirmed_block: Mapped[int | None]
    confirmed_block_hash: Mapped[str | None] = mapped_column(String(66))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class TransactionBroadcast(Base):
    """Public hash/nonce observations only; immutable, never raw signed bytes."""

    __tablename__ = "tx_broadcasts"
    __table_args__ = (
        UniqueConstraint("intent_id", "position"),
        ForeignKeyConstraint(
            ["intent_id", "replaces_hash"], ["tx_broadcasts.intent_id", "tx_broadcasts.tx_hash"]
        ),
        CheckConstraint(
            "nonce ~ '^(0|[1-9][0-9]{0,19})$' AND nonce::numeric < 18446744073709551616",
            name="ck_broadcast_nonce",
        ),
        CheckConstraint("tx_hash ~ '^0x[0-9a-f]{64}$'", name="ck_broadcast_hash"),
        CheckConstraint(
            "position BETWEEN 1 AND 64 AND (position=1)=(replaces_hash IS NULL) "
            "AND (replaces_hash IS NULL OR replaces_hash<>tx_hash)",
            name="ck_broadcast_link",
        ),
    )
    intent_id: Mapped[UUID] = mapped_column(ForeignKey("tx_intents.id"), primary_key=True)
    tx_hash: Mapped[str] = mapped_column(String(66), primary_key=True)
    nonce: Mapped[str] = mapped_column(String(20))
    position: Mapped[int] = mapped_column(Integer)
    replaces_hash: Mapped[str | None] = mapped_column(String(66))
    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class ChainEvent(Base):
    __tablename__ = "chain_events"
    __table_args__ = (
        UniqueConstraint("chain_id", "tx_hash", "log_index", "block_hash"),
        Index(
            "uq_canonical_chain_event",
            "chain_id",
            "tx_hash",
            "log_index",
            unique=True,
            postgresql_where=text("orphaned = false"),
        ),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    chain_id: Mapped[int]
    contract_address: Mapped[str] = mapped_column(String(42))
    tx_hash: Mapped[str] = mapped_column(String(66))
    log_index: Mapped[int]
    block_number: Mapped[int]
    block_hash: Mapped[str] = mapped_column(String(66))
    event_name: Mapped[str] = mapped_column(String(40))
    decoded: Mapped[dict] = mapped_column(JSONB)
    orphaned: Mapped[bool] = mapped_column(default=False)


class DisputeDocument(Base):
    __tablename__ = "dispute_documents"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    milestone_id: Mapped[str] = mapped_column(String(66))
    payee: Mapped[str] = mapped_column(String(42))
    kind: Mapped[str] = mapped_column(String(16))
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    canonical: Mapped[str] = mapped_column(Text)
    digest: Mapped[str] = mapped_column(String(66))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ExecutionReview(Base):
    __tablename__ = "execution_reviews"
    __table_args__ = (UniqueConstraint("project_id", "created_by", "request_key"),)
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    request_key: Mapped[str] = mapped_column(String(36))
    request_hash: Mapped[str] = mapped_column(String(64))
    report: Mapped[dict] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
