"""New explicit preference observations, no inferred historical backfill."""

import sqlalchemy as sa
from alembic import op

revision = "0014"
down_revision = "0013"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "ai_preference_observations",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("analysis_id", sa.Uuid(), sa.ForeignKey("ai_analysis_jobs.id"), nullable=False),
        sa.Column("participant_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("option_id", sa.String(2), nullable=False),
        sa.Column("decision", sa.String(16), nullable=False),
        sa.Column("note", sa.Text(), nullable=False),
        sa.Column(
            "observed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_index(
        "ix_ai_preference_observations_analysis_id", "ai_preference_observations", ["analysis_id"]
    )
    op.execute("""
      CREATE TRIGGER immutable_preference_observation BEFORE UPDATE OR DELETE
        ON ai_preference_observations FOR EACH ROW
        EXECUTE FUNCTION reject_evidence_history_change();
    """)


def downgrade():
    op.drop_table("ai_preference_observations")
