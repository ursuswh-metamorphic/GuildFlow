"""Immutable dry-run execution reviews. No executor worker/signing route."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0013"
down_revision = "0012"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "execution_reviews",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("created_by", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("request_key", sa.String(36), nullable=False),
        sa.Column("request_hash", sa.String(64), nullable=False),
        sa.Column("report", JSONB(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint("project_id", "created_by", "request_key"),
    )
    op.create_index("ix_execution_reviews_project_id", "execution_reviews", ["project_id"])
    op.execute("""
      CREATE TRIGGER immutable_execution_review BEFORE UPDATE OR DELETE ON execution_reviews
        FOR EACH ROW EXECUTE FUNCTION reject_evidence_history_change();
    """)


def downgrade():
    op.drop_table("execution_reviews")
