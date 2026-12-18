"""Optional scoped pointers on immutable discussion events."""

from alembic import op

revision = "0016"
down_revision = "0015"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE ai_discussion_events ADD COLUMN source_link JSONB")


def downgrade():
    if (
        op.get_bind()
        .exec_driver_sql("SELECT 1 FROM ai_discussion_events WHERE source_link IS NOT NULL LIMIT 1")
        .first()
    ):
        raise RuntimeError("Downgrade would discard discussion links")
    op.drop_column("ai_discussion_events", "source_link")
