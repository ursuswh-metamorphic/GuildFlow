"""Authenticated issuer/run identities cannot be rebound concurrently."""

from alembic import op

revision = "0015"
down_revision = "0014"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
      CREATE UNIQUE INDEX uq_witness_issuer_run ON functional_witnesses
        ((report->>'issuerId'),(report->>'runId'))
        WHERE report->>'attestationVerified'='true';
    """)


def downgrade():
    op.drop_index("uq_witness_issuer_run", table_name="functional_witnesses")
