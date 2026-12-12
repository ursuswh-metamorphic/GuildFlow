"""Append-only claimed functional witnesses; no financial table changes."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "functional_witnesses",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("created_by", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("report_hash", sa.String(64), nullable=False),
        sa.Column("report", JSONB(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint("project_id", "created_by", "report_hash"),
    )
    op.create_index("ix_functional_witnesses_project_id", "functional_witnesses", ["project_id"])
    op.execute("""
      CREATE TRIGGER immutable_witness BEFORE UPDATE OR DELETE ON functional_witnesses
        FOR EACH ROW EXECUTE FUNCTION reject_evidence_history_change();
    """)


def downgrade():
    op.drop_table("functional_witnesses")
