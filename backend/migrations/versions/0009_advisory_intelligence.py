"""Add project-scoped advisory intelligence; financial history remains unchanged."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "ai_issues",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("created_by", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_table(
        "ai_discussion_events",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("issue_id", sa.Uuid(), sa.ForeignKey("ai_issues.id")),
        sa.Column("participant_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("sequence", sa.Integer(), nullable=False),
        sa.Column("base_version", sa.String(78), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint("project_id", "sequence"),
        sa.CheckConstraint("sequence>0", name="ck_ai_event_sequence"),
    )
    op.create_table(
        "ai_analysis_jobs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("issue_id", sa.Uuid(), sa.ForeignKey("ai_issues.id"), nullable=False),
        sa.Column("created_by", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("session_id", sa.Uuid(), sa.ForeignKey("sessions.id"), nullable=False),
        sa.Column("sequence", sa.Integer(), nullable=False),
        sa.Column("base_version", sa.String(78), nullable=False),
        sa.Column("request_hash", sa.String(64), nullable=False),
        sa.Column("context_hash", sa.String(64), nullable=False),
        sa.Column("context", JSONB(), nullable=False),
        sa.Column("graph", JSONB(), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("model", sa.String(160)),
        sa.Column("prompt_version", sa.String(80), nullable=False),
        sa.Column("result", JSONB()),
        sa.Column("error_code", sa.String(64)),
        sa.Column("trace", JSONB(), nullable=False),
        sa.Column("lease_until", sa.DateTime(timezone=True)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint("project_id", "created_by", "request_hash"),
        sa.CheckConstraint(
            "status IN ('QUEUED','RUNNING','SUCCEEDED','FAILED','STALE')", name="ck_ai_job_status"
        ),
    )
    op.create_table(
        "ai_preferences",
        sa.Column("analysis_id", sa.Uuid(), sa.ForeignKey("ai_analysis_jobs.id"), primary_key=True),
        sa.Column("option_id", sa.String(2), primary_key=True),
        sa.Column("participant_id", sa.Uuid(), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("decision", sa.String(16), nullable=False),
        sa.Column("note", sa.Text(), nullable=False),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "decision IN ('PREFER','APPROVE','DISAGREE','WITHDRAW')", name="ck_ai_preference"
        ),
    )
    op.create_table(
        "ai_proposal_reviews",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("analysis_id", sa.Uuid(), sa.ForeignKey("ai_analysis_jobs.id"), nullable=False),
        sa.Column("participant_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("decision", sa.String(12), nullable=False),
        sa.Column("payload", JSONB()),
        sa.Column("proposal_id", sa.Uuid(), sa.ForeignKey("proposals.id")),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint("decision IN ('SAVE','REJECT','SUBMIT')", name="ck_ai_review"),
    )
    for table in ["ai_issues", "ai_discussion_events", "ai_analysis_jobs"]:
        op.create_index(f"ix_{table}_project_id", table, ["project_id"])
    for table in ["ai_discussion_events", "ai_proposal_reviews"]:
        op.execute(
            f"CREATE TRIGGER immutable_{table} BEFORE UPDATE OR DELETE ON {table} "
            "FOR EACH ROW EXECUTE FUNCTION reject_evidence_history_change()"
        )
    op.execute("""
      CREATE FUNCTION guard_ai_job_snapshot() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF OLD.status IN ('SUCCEEDED','FAILED','STALE') OR
          ROW(NEW.project_id,NEW.issue_id,NEW.created_by,NEW.session_id,NEW.sequence,
              NEW.base_version,NEW.request_hash,NEW.context_hash,NEW.context,NEW.model,
              NEW.prompt_version,NEW.created_at)
          IS DISTINCT FROM
          ROW(OLD.project_id,OLD.issue_id,OLD.created_by,OLD.session_id,OLD.sequence,
              OLD.base_version,OLD.request_hash,OLD.context_hash,OLD.context,OLD.model,
              OLD.prompt_version,OLD.created_at)
        THEN RAISE EXCEPTION 'Analysis snapshots and terminal results are immutable'
          USING ERRCODE='23514'; END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER immutable_ai_snapshot BEFORE UPDATE ON ai_analysis_jobs
        FOR EACH ROW EXECUTE FUNCTION guard_ai_job_snapshot();
      CREATE TRIGGER immutable_ai_job_delete BEFORE DELETE ON ai_analysis_jobs
        FOR EACH ROW EXECUTE FUNCTION reject_evidence_history_change();
    """)


def downgrade():
    for table in [
        "ai_proposal_reviews",
        "ai_preferences",
        "ai_analysis_jobs",
        "ai_discussion_events",
        "ai_issues",
    ]:
        op.drop_table(table)
    op.execute("DROP FUNCTION guard_ai_job_snapshot()")
