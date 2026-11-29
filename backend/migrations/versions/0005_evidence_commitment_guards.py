"""Append-only evidence, governance review and transaction observations."""

from alembic import op

revision = "0005"
down_revision = "4d83b238843e"
branch_labels = None
depends_on = None

IMMUTABLE = ["evidence_records", "evidence_proofs", "milestone_drafts", "dispute_documents"]


def upgrade():
    op.create_check_constraint(
        "ck_evidence_level",
        "evidence_records",
        "verification_level IN ('RECORDED','SOURCE_VERIFIED')",
    )
    op.create_check_constraint(
        "ck_evidence_batch_status", "evidence_batches", "status IN ('BUILT','CONFIRMED','REORGED')"
    )
    op.create_check_constraint(
        "ck_evidence_batch_receipt",
        "evidence_batches",
        "status <> 'CONFIRMED' OR (confirmed_tx IS NOT NULL AND confirmed_block IS NOT NULL "
        "AND confirmed_block_hash IS NOT NULL)",
    )
    op.execute(
        "CREATE UNIQUE INDEX uq_upload_idempotency "
        "ON evidence_records(contributor_id,source_id) WHERE source_id LIKE 'upload:%'"
    )
    op.execute("""
      CREATE FUNCTION reject_evidence_history_change() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        RAISE EXCEPTION 'Committed evidence/review history is append-only' USING ERRCODE='23514';
      END $$;
    """)
    for table in IMMUTABLE:
        op.execute(
            f"CREATE TRIGGER immutable_history BEFORE UPDATE OR DELETE ON {table} "
            "FOR EACH ROW EXECUTE FUNCTION reject_evidence_history_change()"
        )
    op.execute("""
      CREATE FUNCTION guard_evidence_batch() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF TG_OP='DELETE' THEN
          RAISE EXCEPTION 'Batches are append-only' USING ERRCODE='23514';
        END IF;
        IF ROW(NEW.id,NEW.project_id,NEW.milestone_id,NEW.contributor_wallet,
               NEW.root,NEW.tree,NEW.created_at)
          IS DISTINCT FROM
          ROW(OLD.id,OLD.project_id,OLD.milestone_id,OLD.contributor_wallet,OLD.root,OLD.tree,OLD.created_at)
        THEN RAISE EXCEPTION 'Batch commitment is immutable' USING ERRCODE='23514'; END IF;
        IF OLD.confirmed_tx IS NOT NULL AND
          ROW(NEW.confirmed_tx,NEW.confirmed_block,NEW.confirmed_block_hash) IS DISTINCT FROM
          ROW(OLD.confirmed_tx,OLD.confirmed_block,OLD.confirmed_block_hash)
        THEN RAISE EXCEPTION 'Anchor receipt history is immutable' USING ERRCODE='23514'; END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER immutable_batch BEFORE UPDATE OR DELETE ON evidence_batches
        FOR EACH ROW EXECUTE FUNCTION guard_evidence_batch();
    """)
    op.execute("""
      CREATE FUNCTION guard_reviewed_proposal() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF TG_OP='DELETE' THEN
          RAISE EXCEPTION 'Proposal review history is append-only' USING ERRCODE='23514';
        END IF;
        IF ROW(NEW.id,NEW.project_id,NEW.created_by,NEW.base_version,NEW.kind,NEW.changes,
               NEW.rationale,NEW.electorate,NEW.created_at) IS DISTINCT FROM
           ROW(OLD.id,OLD.project_id,OLD.created_by,OLD.base_version,OLD.kind,OLD.changes,
               OLD.rationale,OLD.electorate,OLD.created_at)
        THEN RAISE EXCEPTION 'Reviewed proposal is immutable' USING ERRCODE='23514'; END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER reviewed_proposal BEFORE UPDATE OR DELETE ON proposals
        FOR EACH ROW EXECUTE FUNCTION guard_reviewed_proposal();
      CREATE FUNCTION guard_agreement_proposal_link() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF NEW.proposal_id IS DISTINCT FROM OLD.proposal_id THEN
          RAISE EXCEPTION 'Frozen proposal binding is immutable' USING ERRCODE='23514';
        END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER frozen_proposal_link BEFORE UPDATE ON agreements
        FOR EACH ROW EXECUTE FUNCTION guard_agreement_proposal_link();
      CREATE FUNCTION guard_settlement_identity() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF EXISTS (SELECT 1 FROM agreements WHERE project_id=OLD.id) AND
          ROW(NEW.escrow_code_hash,NEW.evidence_address,NEW.evidence_code_hash) IS DISTINCT FROM
          ROW(OLD.escrow_code_hash,OLD.evidence_address,OLD.evidence_code_hash)
        THEN RAISE EXCEPTION 'Signed deployment identity is immutable'
          USING ERRCODE='23514'; END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER settlement_identity BEFORE UPDATE ON projects
        FOR EACH ROW EXECUTE FUNCTION guard_settlement_identity();
    """)
    op.execute("""
      CREATE FUNCTION guard_transaction_intent() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF TG_OP='DELETE' THEN
          RAISE EXCEPTION 'Intent history is append-only' USING ERRCODE='23514';
        END IF;
        IF ROW(NEW.id,NEW.project_id,NEW.actor_id,NEW.action,NEW.idempotency_key,
          NEW.payload_hash,NEW.request,NEW.transaction,NEW.expires_at,NEW.created_at)
          IS DISTINCT FROM
          ROW(OLD.id,OLD.project_id,OLD.actor_id,OLD.action,OLD.idempotency_key,
          OLD.payload_hash,OLD.request,OLD.transaction,OLD.expires_at,OLD.created_at)
        THEN RAISE EXCEPTION 'Transaction intent payload is immutable'
          USING ERRCODE='23514'; END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER immutable_intent BEFORE UPDATE OR DELETE ON tx_intents
        FOR EACH ROW EXECUTE FUNCTION guard_transaction_intent();
      CREATE FUNCTION guard_chain_observation() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF TG_OP='DELETE' THEN
          RAISE EXCEPTION 'Chain observations are append-only' USING ERRCODE='23514';
        END IF;
        IF ROW(NEW.id,NEW.project_id,NEW.chain_id,NEW.contract_address,NEW.tx_hash,NEW.log_index,
          NEW.block_number,NEW.block_hash,NEW.event_name,NEW.decoded) IS DISTINCT FROM
          ROW(OLD.id,OLD.project_id,OLD.chain_id,OLD.contract_address,OLD.tx_hash,OLD.log_index,
          OLD.block_number,OLD.block_hash,OLD.event_name,OLD.decoded)
        THEN RAISE EXCEPTION 'Chain observation is immutable' USING ERRCODE='23514'; END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER immutable_chain_event BEFORE UPDATE OR DELETE ON chain_events
        FOR EACH ROW EXECUTE FUNCTION guard_chain_observation();
      CREATE FUNCTION guard_webhook_delivery() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN
        IF TG_OP='DELETE' THEN
          RAISE EXCEPTION 'Webhook deliveries are append-only' USING ERRCODE='23514';
        END IF;
        IF ROW(NEW.id,NEW.delivery_id,NEW.event,NEW.payload_hash,NEW.ciphertext,NEW.received_at)
           IS DISTINCT FROM
           ROW(OLD.id,OLD.delivery_id,OLD.event,OLD.payload_hash,OLD.ciphertext,OLD.received_at)
        THEN RAISE EXCEPTION 'Authenticated webhook bytes are immutable'
          USING ERRCODE='23514'; END IF;
        RETURN NEW;
      END $$;
      CREATE TRIGGER immutable_webhook BEFORE UPDATE OR DELETE ON webhook_inbox
        FOR EACH ROW EXECUTE FUNCTION guard_webhook_delivery();
    """)


def downgrade():
    op.drop_constraint("ck_evidence_batch_receipt", "evidence_batches", type_="check")
    op.drop_constraint("ck_evidence_batch_status", "evidence_batches", type_="check")
    op.drop_constraint("ck_evidence_level", "evidence_records", type_="check")
    op.drop_index("uq_upload_idempotency", table_name="evidence_records")
    for table, trigger, function in [
        ("webhook_inbox", "immutable_webhook", "guard_webhook_delivery"),
        ("chain_events", "immutable_chain_event", "guard_chain_observation"),
        ("tx_intents", "immutable_intent", "guard_transaction_intent"),
        ("projects", "settlement_identity", "guard_settlement_identity"),
        ("agreements", "frozen_proposal_link", "guard_agreement_proposal_link"),
        ("proposals", "reviewed_proposal", "guard_reviewed_proposal"),
        ("evidence_batches", "immutable_batch", "guard_evidence_batch"),
    ]:
        op.execute(f"DROP TRIGGER {trigger} ON {table}")
        op.execute(f"DROP FUNCTION {function}()")
    for table in IMMUTABLE:
        op.execute(f"DROP TRIGGER immutable_history ON {table}")
    op.execute("DROP FUNCTION reject_evidence_history_change()")
