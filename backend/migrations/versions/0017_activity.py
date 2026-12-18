"""Project activity projections and append-only task and vote observations."""

from alembic import op

revision = "0017"
down_revision = "0016"
branch_labels = depends_on = None


def upgrade():
    op.execute("""
    ALTER TABLE tasks ADD COLUMN description text NOT NULL DEFAULT '', ADD COLUMN due_date date;
    ALTER TABLE chain_events ADD COLUMN observed_at timestamptz;
    ALTER TABLE chain_events ALTER COLUMN observed_at SET DEFAULT clock_timestamp();
    CREATE TABLE task_revisions (
      task_id uuid REFERENCES tasks(id), revision integer, actor_id uuid REFERENCES users(id),
      snapshot jsonb NOT NULL, observed_at timestamptz, PRIMARY KEY(task_id,revision)
    );
    INSERT INTO task_revisions SELECT id,revision,NULL,to_jsonb(t),NULL FROM tasks t;
    CREATE FUNCTION track_task() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      IF TG_OP='UPDATE' AND (NEW.revision<>OLD.revision+1 OR NEW.project_id<>OLD.project_id
        OR NEW.id<>OLD.id OR NEW.milestone_id<>OLD.milestone_id) THEN
        RAISE EXCEPTION 'Invalid task revision' USING ERRCODE='23514';
      END IF;
      INSERT INTO task_revisions VALUES (NEW.id, NEW.revision,
        nullif(current_setting('guildflow.actor',true),'')::uuid, to_jsonb(NEW),clock_timestamp());
      RETURN NEW;
    END $$;
    CREATE TRIGGER track_task AFTER INSERT OR UPDATE ON tasks
      FOR EACH ROW EXECUTE FUNCTION track_task();
    CREATE TABLE vote_observations (
      id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, proposal_id uuid REFERENCES proposals(id),
      voter_id uuid REFERENCES users(id), vote text NOT NULL, observed_at timestamptz NOT NULL
    );
    INSERT INTO vote_observations(proposal_id,voter_id,vote,observed_at)
      SELECT proposal_id,voter_id,vote,updated_at FROM votes;
    CREATE FUNCTION track_vote() RETURNS trigger LANGUAGE plpgsql AS $$
    BEGIN
      INSERT INTO vote_observations(proposal_id,voter_id,vote,observed_at)
        VALUES(NEW.proposal_id,NEW.voter_id,NEW.vote,clock_timestamp());
      RETURN NEW;
    END $$;
    CREATE TRIGGER track_vote AFTER INSERT OR UPDATE ON votes
      FOR EACH ROW EXECUTE FUNCTION track_vote();
    CREATE TABLE inbox_reads (
      recipient uuid REFERENCES users(id), event_key text, seen_at timestamptz DEFAULT now(),
      PRIMARY KEY(recipient,event_key)
    );
    CREATE TRIGGER fixed_revision BEFORE UPDATE OR DELETE ON task_revisions
      FOR EACH ROW EXECUTE FUNCTION guard_append_only_commitment();
    CREATE TRIGGER fixed_vote BEFORE UPDATE OR DELETE ON vote_observations
      FOR EACH ROW EXECUTE FUNCTION guard_append_only_commitment();
    CREATE INDEX discussion_issue_page ON ai_discussion_events(project_id,issue_id,sequence);
    CREATE INDEX issue_page ON ai_issues(project_id,created_at,id);

    ALTER TABLE evidence_records ADD COLUMN task_revision integer;
    ALTER TABLE ai_discussion_events ADD COLUMN task_revision integer;
    CREATE FUNCTION pin_task_revision() RETURNS trigger LANGUAGE plpgsql AS $$
    DECLARE ref uuid;
    BEGIN
      IF TG_TABLE_NAME='evidence_records' THEN ref:=NEW.task_id;
      ELSIF NEW.source_link->>'kind'='TASK' THEN
        ref:=(NEW.source_link->>'targetId')::uuid;
      ELSE RETURN NEW;
      END IF;
      SELECT revision INTO STRICT NEW.task_revision FROM tasks
        WHERE id=ref AND project_id=NEW.project_id FOR SHARE;
      RETURN NEW;
    END $$;
    CREATE TRIGGER evidence_task_version BEFORE INSERT ON evidence_records
      FOR EACH ROW EXECUTE FUNCTION pin_task_revision();
    CREATE TRIGGER discussion_task_version BEFORE INSERT ON ai_discussion_events
      FOR EACH ROW EXECUTE FUNCTION pin_task_revision();
    CREATE VIEW project_activity(project_id,event_key,kind,actor_id,entity,at_time,
      headline,detail,related,recipient) AS
      SELECT t.project_id,'task/'||t.id||'/'||r.revision,'TASK',r.actor_id,t.id::text,r.observed_at,
        CASE WHEN r.observed_at IS NULL THEN 'Legacy snapshot'
          WHEN r.revision=1 THEN 'Task created' ELSE 'Task revised' END || ' · r'||r.revision,
        r.snapshot->>'title',t.milestone_id,
        CASE WHEN r.revision=1 OR (r.snapshot->>'assignee_id') IS DISTINCT FROM
          (prev.snapshot->>'assignee_id') THEN (r.snapshot->>'assignee_id')::uuid END
        FROM task_revisions r JOIN tasks t ON t.id=r.task_id
        LEFT JOIN task_revisions prev ON prev.task_id=r.task_id AND prev.revision=r.revision-1
    UNION ALL SELECT project_id,'milestone/'||id,'MILESTONE',created_by,id::text,created_at,
      'Milestone draft · r'||revision,payload->>'title',milestone_id,NULL FROM milestone_drafts
    UNION ALL SELECT project_id,'agreement/'||id,'AGREEMENT',NULL,id::text,created_at,
      'Agreement v'||version||' · current '||status,manifest_hash,proposal_id::text,NULL
        FROM agreements
    UNION ALL SELECT a.project_id,'signature/'||s.id,'SIGNATURE',s.user_id,a.id::text,s.signed_at,
      'Signed version '||a.version,a.manifest_hash,NULL,NULL FROM signatures s
        JOIN agreements a ON a.id=s.agreement_id
    UNION ALL SELECT project_id,'issue/'||id,'ISSUE',created_by,id::text,created_at,
      'Issue opened',title,NULL,NULL FROM ai_issues
    UNION ALL SELECT project_id,'discussion/'||id,
      CASE WHEN source_link->>'kind'='REQUIREMENT' THEN 'REVIEW' ELSE 'DISCUSSION' END,
      participant_id,id::text,created_at,
      '#'||sequence||' · v'||base_version||' · '||coalesce(source_link->>'decision',
        source_link->>'kind','Message'),message,issue_id::text,NULL FROM ai_discussion_events
    UNION ALL SELECT project_id,'analysis/'||id,'AI',created_by,id::text,created_at,
      'AI advisory job · '||status,'Agreement v'||base_version,issue_id::text,NULL
        FROM ai_analysis_jobs
    UNION ALL SELECT project_id,'proposal/'||id,'PROPOSAL',created_by,id::text,created_at,
      'Proposed change · current '||status,rationale,NULL,NULL FROM proposals
    UNION ALL SELECT p.project_id,'vote/'||v.id,'VOTE',v.voter_id,p.id::text,v.observed_at,
      'Advisory vote · '||v.vote,p.kind,NULL,NULL FROM vote_observations v
        JOIN proposals p ON p.id=v.proposal_id
    UNION ALL SELECT project_id,'evidence/'||id,'EVIDENCE',contributor_id,id,created_at,
      CASE WHEN supersedes_id IS NULL THEN 'Evidence recorded' ELSE 'Evidence supersession' END
        ||' · '||verification_level,canonical_jcs::jsonb->>'summary',task_id::text,NULL
        FROM evidence_records
    UNION ALL SELECT project_id,'chain/'||id,'CHAIN',NULL,tx_hash,observed_at,
      event_name,'Confirmed block '||block_number||' · log '||log_index,
      decoded->'topics'->>2,NULL FROM chain_events WHERE NOT orphaned;
    """)


def downgrade():
    if (
        op.get_bind()
        .exec_driver_sql(
            "SELECT 1 FROM task_revisions WHERE observed_at IS NOT NULL UNION ALL "
            "SELECT 1 FROM inbox_reads UNION ALL SELECT 1 FROM vote_observations "
            "UNION ALL SELECT 1 FROM evidence_records WHERE task_revision IS NOT NULL "
            "UNION ALL SELECT 1 FROM ai_discussion_events WHERE task_revision IS NOT NULL "
            "UNION ALL SELECT 1 FROM chain_events WHERE observed_at IS NOT NULL LIMIT 1"
        )
        .first()
    ):
        raise RuntimeError("Preserve recorded activity")
    op.execute("""
    DROP VIEW project_activity;
    DROP TRIGGER evidence_task_version ON evidence_records;
    DROP TRIGGER discussion_task_version ON ai_discussion_events;
    DROP FUNCTION pin_task_revision();
    ALTER TABLE evidence_records DROP COLUMN task_revision;
    ALTER TABLE ai_discussion_events DROP COLUMN task_revision;
    DROP INDEX discussion_issue_page,issue_page;
    DROP TRIGGER track_vote ON votes;
    DROP TRIGGER track_task ON tasks;
    DROP FUNCTION track_task(),track_vote();
    DROP TABLE task_revisions,vote_observations,inbox_reads;
    ALTER TABLE tasks DROP COLUMN description,DROP COLUMN due_date;
    ALTER TABLE chain_events DROP COLUMN observed_at;
    """)
