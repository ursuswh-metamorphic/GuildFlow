"""Consent-bound versioned metadata assessments; no financial/schema rewrites."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "ai_alignment_jobs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("created_by", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("session_id", sa.Uuid(), sa.ForeignKey("sessions.id"), nullable=False),
        sa.Column("request_hash", sa.String(64), nullable=False),
        sa.Column("context_hash", sa.String(64), nullable=False),
        sa.Column("selection", JSONB(), nullable=False),
        sa.Column("base_version", sa.String(78), nullable=False),
        sa.Column("model", sa.String(160), nullable=False),
        sa.Column("provider_id", sa.String(64), nullable=False),
        sa.Column("prompt_version", sa.String(80), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("result", JSONB()),
        sa.Column("error_code", sa.String(64)),
        sa.Column("trace", JSONB(), nullable=False),
        sa.Column("lease_until", sa.DateTime(timezone=True)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint("project_id", "created_by", "request_hash"),
        sa.CheckConstraint(
            "status IN ('QUEUED','RUNNING','SUCCEEDED','FAILED','STALE','CANCELLED')"
        ),
    )
    op.create_index("ix_ai_alignment_jobs_project_id", "ai_alignment_jobs", ["project_id"])
    op.execute("""
      CREATE FUNCTION guard_alignment_job() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF OLD.status IN ('SUCCEEDED','FAILED','STALE','CANCELLED') OR
          ROW(NEW.project_id,NEW.created_by,NEW.session_id,NEW.request_hash,NEW.context_hash,
              NEW.selection,NEW.base_version,NEW.model,NEW.provider_id,NEW.prompt_version,NEW.created_at)
          IS DISTINCT FROM
          ROW(OLD.project_id,OLD.created_by,OLD.session_id,OLD.request_hash,OLD.context_hash,
              OLD.selection,OLD.base_version,OLD.model,OLD.provider_id,OLD.prompt_version,OLD.created_at)
          OR (OLD.status='QUEUED' AND NEW.status NOT IN ('RUNNING','CANCELLED'))
          OR (OLD.status='RUNNING' AND NEW.status NOT IN ('SUCCEEDED','FAILED','STALE'))
        THEN RAISE EXCEPTION 'Alignment consent and terminal observations are immutable'
          USING ERRCODE='23514'; END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER immutable_alignment_job BEFORE UPDATE ON ai_alignment_jobs
        FOR EACH ROW EXECUTE FUNCTION guard_alignment_job();
      CREATE TRIGGER immutable_alignment_delete BEFORE DELETE ON ai_alignment_jobs
        FOR EACH ROW EXECUTE FUNCTION reject_evidence_history_change();
    """)


def downgrade():
    op.drop_table("ai_alignment_jobs")
    op.execute("DROP FUNCTION guard_alignment_job()")
