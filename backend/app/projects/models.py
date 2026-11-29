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
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.models import Base


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        UniqueConstraint(
            "chain_id", "registry_address", "chain_project_id", name="uq_chain_project_deployment"
        ),
        CheckConstraint("status IN ('DRAFT','ACTIVE','ARCHIVED')", name="ck_project_status"),
        CheckConstraint("active_version >= 0", name="ck_project_active_version"),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    guild_id: Mapped[UUID] = mapped_column(ForeignKey("guilds.id"), index=True)
    name: Mapped[str] = mapped_column(String(160))
    chain_id: Mapped[int] = mapped_column(Integer)
    chain_project_id: Mapped[str | None] = mapped_column(String(66))
    registry_address: Mapped[str | None] = mapped_column(String(42))
    registry_code_hash: Mapped[str | None] = mapped_column(String(66))
    escrow_address: Mapped[str | None] = mapped_column(String(42))
    escrow_code_hash: Mapped[str | None] = mapped_column(String(66))
    evidence_address: Mapped[str | None] = mapped_column(String(42))
    evidence_code_hash: Mapped[str | None] = mapped_column(String(66))
    token_address: Mapped[str | None] = mapped_column(String(42))
    status: Mapped[str] = mapped_column(String(16), default="DRAFT")
    active_version: Mapped[Decimal] = mapped_column(Numeric(78, 0), default=0)
    lead_user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    created_by: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class ProjectParty(Base):
    __tablename__ = "project_parties"
    __table_args__ = (
        UniqueConstraint("project_id", "wallet_address", name="uq_project_wallet"),
        Index(
            "uq_project_client", "project_id", unique=True, postgresql_where=text("role = 'CLIENT'")
        ),
        Index(
            "uq_project_resolver",
            "project_id",
            unique=True,
            postgresql_where=text("role = 'RESOLVER'"),
        ),
        CheckConstraint(
            "role IN ('CLIENT','CONTRIBUTOR','RESOLVER')", name="ck_project_party_role"
        ),
    )
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), primary_key=True)
    wallet_address: Mapped[str] = mapped_column(String(42))
    role: Mapped[str] = mapped_column(String(16))
