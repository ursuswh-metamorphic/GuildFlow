"""Append-only nonce-bound broadcast observations; existing intent payloads unchanged."""

import sqlalchemy as sa
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "tx_broadcasts",
        sa.Column("intent_id", sa.Uuid(), sa.ForeignKey("tx_intents.id"), primary_key=True),
        sa.Column("tx_hash", sa.String(66), primary_key=True),
        sa.Column("nonce", sa.String(20), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("replaces_hash", sa.String(66), nullable=True),
        sa.Column(
            "observed_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["intent_id", "replaces_hash"], ["tx_broadcasts.intent_id", "tx_broadcasts.tx_hash"]
        ),
        sa.CheckConstraint(
            "nonce ~ '^(0|[1-9][0-9]{0,19})$' AND nonce::numeric < 18446744073709551616",
            name="ck_broadcast_nonce",
        ),
        sa.CheckConstraint("tx_hash ~ '^0x[0-9a-f]{64}$'", name="ck_broadcast_hash"),
        sa.UniqueConstraint("intent_id", "position"),
        sa.CheckConstraint(
            "position BETWEEN 1 AND 64 AND (position=1)=(replaces_hash IS NULL) "
            "AND (replaces_hash IS NULL OR replaces_hash<>tx_hash)",
            name="ck_broadcast_link",
        ),
    )
    op.execute("""
      CREATE TRIGGER immutable_broadcast BEFORE UPDATE OR DELETE ON tx_broadcasts
        FOR EACH ROW EXECUTE FUNCTION reject_evidence_history_change();
      CREATE FUNCTION guard_broadcast_nonce() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        PERFORM 1 FROM tx_intents WHERE id=NEW.intent_id FOR UPDATE;
        IF EXISTS (SELECT 1 FROM tx_broadcasts WHERE intent_id=NEW.intent_id AND nonce<>NEW.nonce)
        THEN RAISE EXCEPTION 'Broadcast nonce is fixed for an intent' USING ERRCODE='23514'; END IF;
        IF NEW.position>1 AND NOT EXISTS (SELECT 1 FROM tx_broadcasts
          WHERE intent_id=NEW.intent_id AND tx_hash=NEW.replaces_hash AND position=NEW.position-1)
        THEN RAISE EXCEPTION 'Broadcast predecessor is not sequential'
          USING ERRCODE='23514'; END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER fixed_broadcast_nonce BEFORE INSERT ON tx_broadcasts
        FOR EACH ROW EXECUTE FUNCTION guard_broadcast_nonce();
    """)


def downgrade():
    op.execute("DROP TRIGGER fixed_broadcast_nonce ON tx_broadcasts")
    op.execute("DROP FUNCTION guard_broadcast_nonce()")
    op.drop_table("tx_broadcasts")
