from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, DateTime, ForeignKey, Numeric, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models import Base


class ChainSync(Base):
    __tablename__ = "chain_sync"
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), primary_key=True)
    next_block: Mapped[int] = mapped_column(BigInteger, default=0)
    checkpoint_height: Mapped[int | None] = mapped_column(BigInteger)
    checkpoint_hash: Mapped[str | None] = mapped_column(String(66))
    target_height: Mapped[int | None] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(24), default="SYNCING")
    error_code: Mapped[str | None] = mapped_column(String(64))
    canonical_version: Mapped[Decimal] = mapped_column(Numeric(78, 0), default=0)
    missing_manifests: Mapped[list] = mapped_column(JSONB, default=list)
    reorg_count: Mapped[int] = mapped_column(default=0)
    retry_after: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ChainCheckpoint(Base):
    __tablename__ = "chain_checkpoints"
    __table_args__ = (UniqueConstraint("project_id", "height", "block_hash"),)
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    height: Mapped[int] = mapped_column(BigInteger)
    block_hash: Mapped[str] = mapped_column(String(66))
    orphaned: Mapped[bool] = mapped_column(default=False)


class ChainReorg(Base):
    __tablename__ = "chain_reorgs"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    previous_height: Mapped[int] = mapped_column(BigInteger)
    previous_hash: Mapped[str] = mapped_column(String(66))
    ancestor_height: Mapped[int] = mapped_column(BigInteger)
    ancestor_hash: Mapped[str | None] = mapped_column(String(66))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
