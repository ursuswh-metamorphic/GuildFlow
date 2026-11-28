"""Database guards for immutable signing candidates and activated project parties."""

from alembic import op

revision = "0003"
down_revision = "13178509505b"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint(
        "ck_agreement_confirmation",
        "agreements",
        "status NOT IN ('ACTIVE','SUPERSEDED') OR "
        "(confirmed_tx IS NOT NULL AND confirmed_block IS NOT NULL "
        "AND confirmed_block_hash IS NOT NULL)",
    )
    op.execute("""
        CREATE FUNCTION guard_frozen_agreement() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          IF TG_OP = 'DELETE' THEN
            RAISE EXCEPTION 'Frozen agreement history cannot be deleted' USING ERRCODE='23514';
          END IF;
          IF ROW(NEW.id, NEW.project_id, NEW.version, NEW.prev_hash, NEW.manifest_jcs,
                 NEW.manifest_hash, NEW.terms_root, NEW.parties_hash, NEW.typed_digest,
                 NEW.typed_data, NEW.parties_snapshot, NEW.sign_deadline, NEW.created_at)
             IS DISTINCT FROM
             ROW(OLD.id, OLD.project_id, OLD.version, OLD.prev_hash, OLD.manifest_jcs,
                 OLD.manifest_hash, OLD.terms_root, OLD.parties_hash, OLD.typed_digest,
                 OLD.typed_data, OLD.parties_snapshot, OLD.sign_deadline, OLD.created_at) THEN
            RAISE EXCEPTION 'Frozen agreement payload is immutable' USING ERRCODE='23514';
          END IF;
          IF OLD.confirmed_tx IS NOT NULL AND
             ROW(NEW.confirmed_tx,NEW.confirmed_block,NEW.confirmed_block_hash)
             IS DISTINCT FROM
             ROW(OLD.confirmed_tx,OLD.confirmed_block,OLD.confirmed_block_hash) THEN
            RAISE EXCEPTION 'Activation facts are immutable' USING ERRCODE='23514';
          END IF;
          IF NEW.status IN ('ACTIVE','SUPERSEDED') AND
             (NEW.confirmed_tx IS NULL OR NEW.confirmed_block IS NULL OR
              NEW.confirmed_block_hash IS NULL) THEN
            RAISE EXCEPTION 'Confirmed activation facts required' USING ERRCODE='23514';
          END IF;
          RETURN NEW;
        END $$;
        CREATE TRIGGER frozen_agreement BEFORE UPDATE OR DELETE ON agreements
          FOR EACH ROW EXECUTE FUNCTION guard_frozen_agreement();
    """)
    op.execute("""
        CREATE FUNCTION guard_append_only_commitment() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          RAISE EXCEPTION 'Committed terms and signatures are append-only' USING ERRCODE='23514';
        END $$;
        CREATE TRIGGER immutable_terms BEFORE UPDATE OR DELETE ON agreement_terms
          FOR EACH ROW EXECUTE FUNCTION guard_append_only_commitment();
        CREATE TRIGGER immutable_signatures BEFORE UPDATE OR DELETE ON signatures
          FOR EACH ROW EXECUTE FUNCTION guard_append_only_commitment();
    """)
    op.execute("""
        CREATE FUNCTION guard_activated_party() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE target uuid; activated numeric;
        BEGIN
          IF TG_OP = 'INSERT' THEN target := NEW.project_id; ELSE target := OLD.project_id; END IF;
          SELECT active_version INTO activated FROM projects WHERE id=target FOR UPDATE;
          IF activated > 0 OR EXISTS (
            SELECT 1 FROM agreements WHERE project_id=target AND status IN ('SIGNING','SUBMITTED')
          ) THEN
            RAISE EXCEPTION 'Activated or signing parties are immutable' USING ERRCODE='23514';
          END IF;
          IF TG_OP='UPDATE' AND NEW.project_id <> OLD.project_id THEN
            RAISE EXCEPTION 'Party project identity is immutable' USING ERRCODE='23514';
          END IF;
          IF TG_OP='DELETE' THEN RETURN OLD; ELSE RETURN NEW; END IF;
        END $$;
        CREATE TRIGGER activated_party BEFORE INSERT OR UPDATE OR DELETE ON project_parties
          FOR EACH ROW EXECUTE FUNCTION guard_activated_party();
    """)
    op.execute("""
        CREATE FUNCTION guard_signed_project() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          IF OLD.active_version > 0 OR EXISTS (
            SELECT 1 FROM agreements WHERE project_id=OLD.id
          ) THEN
            IF ROW(NEW.chain_id,NEW.registry_address,NEW.registry_code_hash,
                   NEW.escrow_address,NEW.token_address,NEW.lead_user_id,NEW.guild_id,NEW.created_by)
               IS DISTINCT FROM
               ROW(OLD.chain_id,OLD.registry_address,OLD.registry_code_hash,
                   OLD.escrow_address,OLD.token_address,OLD.lead_user_id,OLD.guild_id,OLD.created_by)
            THEN
              RAISE EXCEPTION 'Signed project identity is immutable' USING ERRCODE='23514';
            END IF;
          END IF;
          IF (OLD.active_version > 0 OR EXISTS (
            SELECT 1 FROM agreements WHERE project_id=OLD.id AND status IN ('SIGNING','SUBMITTED')
          )) AND NEW.chain_project_id IS DISTINCT FROM OLD.chain_project_id THEN
            RAISE EXCEPTION 'Signing project identifier is immutable' USING ERRCODE='23514';
          END IF;
          IF NEW.active_version < OLD.active_version THEN
            RAISE EXCEPTION 'Activation projection cannot silently move backwards'
              USING ERRCODE='23514';
          END IF;
          RETURN NEW;
        END $$;
        CREATE TRIGGER signed_project BEFORE UPDATE ON projects
          FOR EACH ROW EXECUTE FUNCTION guard_signed_project();
    """)


def downgrade() -> None:
    op.execute("DROP TRIGGER signed_project ON projects")
    op.execute("DROP FUNCTION guard_signed_project()")
    op.execute("DROP TRIGGER activated_party ON project_parties")
    op.execute("DROP FUNCTION guard_activated_party()")
    op.execute("DROP TRIGGER immutable_signatures ON signatures")
    op.execute("DROP TRIGGER immutable_terms ON agreement_terms")
    op.execute("DROP FUNCTION guard_append_only_commitment()")
    op.execute("DROP TRIGGER frozen_agreement ON agreements")
    op.execute("DROP FUNCTION guard_frozen_agreement()")
    op.drop_constraint("ck_agreement_confirmation", "agreements", type_="check")
