"""Retain party and namespace locks even when an external manifest is unavailable."""

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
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


PARTY = "IF EXISTS (SELECT 1 FROM agreements WHERE project_id=target"
PARTY_HISTORY = """IF EXISTS (SELECT 1 FROM chain_events WHERE project_id=target
  AND event_name='AgreementActivated') OR EXISTS (
  SELECT 1 FROM agreements WHERE project_id=target"""
PROJECT = "OLD.active_version > 0 OR EXISTS ("
PROJECT_HISTORY = """OLD.active_version > 0 OR EXISTS (
  SELECT 1 FROM chain_events WHERE project_id=OLD.id AND event_name='AgreementActivated'
) OR EXISTS ("""


def upgrade():
    # Include orphaned observations: losing canonicality must never unlock established identities.
    replace_guard("guard_activated_party", PARTY, PARTY_HISTORY)
    replace_guard("guard_signed_project", PROJECT, PROJECT_HISTORY)


def downgrade():
    replace_guard("guard_signed_project", PROJECT_HISTORY, PROJECT)
    replace_guard("guard_activated_party", PARTY_HISTORY, PARTY)
