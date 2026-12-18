"""Backup only a disposable pytest schema. Never read the operator's deployment."""

import hashlib
import os
import re
from uuid import uuid4

from eth_hash.auto import keccak
from pydantic import SecretStr
from sqlalchemy import create_engine, text

from app.evidence.storage import decrypt
from scripts.private_backup import command, pack, seal, unseal


def verify_recovery(api):
    container = os.environ["GF_TEST_PG_CONTAINER"]
    assert os.getenv("GITHUB_ACTIONS") == "true"
    assert re.fullmatch("[0-9a-f]{64}", container)
    url = api.state.engine.url
    assert url.host == "127.0.0.1" and url.port == 15432 and url.database == "guildflow"
    with api.state.engine.connect() as db:
        schema = db.scalar(text("select current_schema()"))
    assert re.fullmatch("guildflow_test_[0-9a-f]{32}", schema)
    target = "gf_restore_" + uuid4().hex
    prefix = ["docker", "exec", "-i", container]
    dump = command([*prefix, "pg_dump", "-U", "guildflow", "-Fc", "-n", schema, "guildflow"])
    settings = api.state.settings
    packed, _ = pack(dump, settings.evidence_encryption_key.get_secret_value(), source=schema)
    key = os.urandom(32)
    encrypted = seal(packed, key)
    recovered, evidence, metadata = unseal(encrypted, key)
    assert metadata["source"] == schema and dump == recovered
    command([*prefix, "createdb", "-U", "guildflow", target])
    command([*prefix, "pg_restore", "--exit-on-error", "-U", "guildflow", "-d", target], recovered)
    restored = create_engine(url.set(database=target))
    try:
        with restored.connect() as copy, api.state.engine.connect() as original:
            assert copy.scalar(text("select current_schema()")) == schema
            for table in (
                "projects",
                "guild_members",
                "project_parties",
                "agreements",
                "signatures",
                "ai_discussion_events",
                "tasks",
                "task_revisions",
                "evidence_records",
                "proposals",
                "votes",
                "vote_observations",
                "tx_intents",
                "chain_events",
                "inbox_reads",
            ):
                query = text(f"SELECT to_jsonb(t)::text FROM {table} t ORDER BY 1")
                rows = original.scalars(query).all()
                assert rows, table
                digest = hashlib.sha256("\n".join(rows).encode()).digest()
                assert hashlib.sha256("\n".join(copy.scalars(query)).encode()).digest() == digest, (
                    table
                )
            recovered_settings = settings.model_copy(
                update={"evidence_encryption_key": SecretStr(evidence.decode())}
            )
            for row in copy.execute(text("SELECT * FROM evidence_records")).mappings():
                raw = decrypt(
                    recovered_settings,
                    row["snapshot_ciphertext"],
                    f"snapshot:{row['project_id']}:{row['id']}",
                )
                assert "0x" + keccak(raw).hex() == row["content_hash"]
                assert row["task_revision"] is not None
            assert copy.scalar(text("SELECT active_version FROM projects")) == 2
            assert (
                copy.scalar(
                    text("""SELECT count(*) FROM project_activity
              WHERE headline='TrancheSettled'""")
                )
                == 6
            )
    finally:
        restored.dispose()
    # The entire isolated CI service, including the new database, is discarded by Actions.
