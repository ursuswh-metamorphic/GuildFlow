"""Persistent canonical checkpoints; preserve historical commitments during reorg recovery."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def replace_guard(name, old, new):
    body = (
        op.get_bind()
        .execute(sa.text("SELECT pg_get_functiondef(to_regproc(:name))"), {"name": name})
        .scalar_one()
    )
    if old not in body:
        raise RuntimeError("Unexpected existing guard definition: " + name)
    op.execute(body.replace(old, new))


REGRESSION = "IF NEW.active_version < OLD.active_version THEN"
RECOVERY = """IF NEW.active_version < OLD.active_version AND NOT EXISTS (
  SELECT 1 FROM chain_sync WHERE project_id=OLD.id AND status='REORGED'
  AND canonical_version=NEW.active_version AND checkpoint_hash IS NOT NULL
) THEN"""
PARTY = "IF activated > 0 OR EXISTS ("
PINNED = """IF EXISTS (SELECT 1 FROM agreements WHERE project_id=target
  AND confirmed_tx IS NOT NULL) OR activated > 0 OR EXISTS ("""
NAMESPACE = "project_id=OLD.id AND status IN ('SIGNING','SUBMITTED')"
LOCKED = "project_id=OLD.id AND (confirmed_tx IS NOT NULL OR status IN ('SIGNING','SUBMITTED'))"


def upgrade():
    op.create_table(
        "chain_sync",
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id"), primary_key=True),
        sa.Column("next_block", sa.BigInteger(), nullable=False),
        sa.Column("checkpoint_height", sa.BigInteger()),
        sa.Column("checkpoint_hash", sa.String(66)),
        sa.Column("target_height", sa.BigInteger()),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("error_code", sa.String(64)),
        sa.Column("canonical_version", sa.Numeric(78, 0), nullable=False),
        sa.Column("missing_manifests", postgresql.JSONB(), nullable=False),
        sa.Column("reorg_count", sa.Integer(), nullable=False),
        sa.Column("retry_after", sa.DateTime(timezone=True)),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_table(
        "chain_checkpoints",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("height", sa.BigInteger(), nullable=False),
        sa.Column("block_hash", sa.String(66), nullable=False),
        sa.Column("orphaned", sa.Boolean(), nullable=False),
        sa.UniqueConstraint("project_id", "height", "block_hash"),
    )
    op.create_index("ix_chain_checkpoints_project_id", "chain_checkpoints", ["project_id"])
    op.create_table(
        "chain_reorgs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("previous_height", sa.BigInteger(), nullable=False),
        sa.Column("previous_hash", sa.String(66), nullable=False),
        sa.Column("ancestor_height", sa.BigInteger(), nullable=False),
        sa.Column("ancestor_hash", sa.String(66)),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    )
    op.create_index("ix_chain_reorgs_project_id", "chain_reorgs", ["project_id"])
    replace_guard("guard_signed_project", REGRESSION, RECOVERY)
    replace_guard("guard_signed_project", NAMESPACE, LOCKED)
    replace_guard("guard_activated_party", PARTY, PINNED)
    op.execute("""CREATE TRIGGER immutable_reorg BEFORE UPDATE OR DELETE ON chain_reorgs
      FOR EACH ROW EXECUTE FUNCTION guard_append_only_commitment()""")
    op.execute("""CREATE FUNCTION guard_chain_checkpoint() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF TG_OP='DELETE' THEN RAISE EXCEPTION 'Checkpoint history is append-only'
          USING ERRCODE='23514'; END IF;
        IF ROW(NEW.id,NEW.project_id,NEW.height,NEW.block_hash) IS DISTINCT FROM
          ROW(OLD.id,OLD.project_id,OLD.height,OLD.block_hash) THEN
          RAISE EXCEPTION 'Checkpoint identity is immutable' USING ERRCODE='23514'; END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER immutable_checkpoint BEFORE UPDATE OR DELETE ON chain_checkpoints
        FOR EACH ROW EXECUTE FUNCTION guard_chain_checkpoint();""")


def downgrade():
    replace_guard("guard_activated_party", PINNED, PARTY)
    replace_guard("guard_signed_project", LOCKED, NAMESPACE)
    replace_guard("guard_signed_project", RECOVERY, REGRESSION)
    op.execute("DROP TRIGGER immutable_checkpoint ON chain_checkpoints")
    op.execute("DROP FUNCTION guard_chain_checkpoint()")
    op.execute("DROP TRIGGER immutable_reorg ON chain_reorgs")
    op.drop_table("chain_reorgs")
    op.drop_table("chain_checkpoints")
    op.drop_table("chain_sync")
