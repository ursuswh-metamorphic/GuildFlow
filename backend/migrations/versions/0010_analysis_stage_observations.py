"""Retain validated advisory stages without reopening or retrying failed jobs."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "ai_analysis_jobs",
        sa.Column("stage_results", JSONB(), nullable=False, server_default=sa.text("'{}'::jsonb")),
    )
    op.execute("""
      CREATE FUNCTION guard_ai_stage_observations() RETURNS trigger LANGUAGE plpgsql AS $$
      DECLARE item record;
      BEGIN
        IF jsonb_typeof(NEW.stage_results) <> 'object' THEN
          RAISE EXCEPTION 'Stage observations must be an object' USING ERRCODE='23514';
        END IF;
        FOR item IN SELECT * FROM jsonb_each(OLD.stage_results) LOOP
          IF NEW.stage_results->item.key IS DISTINCT FROM item.value THEN
            RAISE EXCEPTION 'Validated stage observations cannot be overwritten'
              USING ERRCODE='23514';
          END IF;
        END LOOP;
        RETURN NEW;
      END $$;
      CREATE TRIGGER immutable_ai_stage_observations BEFORE UPDATE ON ai_analysis_jobs
        FOR EACH ROW EXECUTE FUNCTION guard_ai_stage_observations();
    """)


def downgrade():
    op.execute("DROP TRIGGER immutable_ai_stage_observations ON ai_analysis_jobs")
    op.execute("DROP FUNCTION guard_ai_stage_observations()")
    op.drop_column("ai_analysis_jobs", "stage_results")
