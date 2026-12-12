"""New synthetic journals only. No owner acceptance, original grant or RPC send."""

import os
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from test_executor import Chain, mandate, signed

from app.core.private_files import (
    PrivateFileError,
    atomic_private_file,
    operator_location,
    private_directory,
)
from app.settlement import journal_backup, journal_integrity
from app.settlement.executor import Denied, Executor, Journal


@pytest.fixture
def store(tmp_path):
    directory = private_directory(tmp_path / "protected", create=True)
    key, encryption = (
        journal_backup.ProtectionKey(os.urandom(32)),
        journal_backup.ProtectionKey(os.urandom(32)),
    )
    journal = Journal(directory / "fresh.sqlite", integrity_key=key)
    m = mandate()
    journal.register(m, signed(m))
    return directory, key, encryption, journal, m


def test_authenticated_backup_restore_is_complete_private_and_readback_only(store):
    directory, key, encryption, journal, m = store
    original = journal.inspect()
    manifest = journal_backup.backup(journal, directory / "one.gfb", encryption)
    assert manifest["root"] == original["root"] and manifest["authenticated"]
    assert b"SQLite format" not in (directory / "one.gfb").read_bytes()
    memory, checked = journal_backup.read_backup(directory / "one.gfb", encryption, key, "fixture")
    memory.close()
    assert checked == manifest
    restored = journal_backup.restore(
        directory / "one.gfb", directory / "restored.sqlite", encryption, key
    )
    assert restored["state"] == "RESTORED_READBACK_ONLY"
    reopened = Journal(directory / "restored.sqlite", integrity_key=key, create=False)
    assert reopened.inspect()["counts"]["mandates"] == 1
    chain = Chain(m)
    with pytest.raises(Denied, match="RESTORED_JOURNAL_READBACK_ONLY"):
        Executor(reopened, chain).execute(m.mandateId)
    assert chain.sent == 0
    assert journal.inspect() == original  # backup/restore never edits source authorization
    new = m.model_copy(update={"mandateId": uuid4(), "authorizationNonce": "0x" + "02" * 32})
    with pytest.raises(Denied, match="READBACK_ONLY"):
        reopened.register(new, signed(new))


def test_restore_uncertain_broadcast_recovers_same_nonce_without_second_send(store):
    directory, key, encryption, journal, m = store
    chain = Chain(m)
    chain.fail_send = True
    executor = Executor(journal, chain)
    assert executor.execute(m.mandateId)["state"] == "PENDING"
    assert chain.sent == 1
    journal_backup.backup(journal, directory / "pending.gfb", encryption)
    journal_backup.restore(
        directory / "pending.gfb", directory / "readback.sqlite", encryption, key
    )
    restored = Executor(Journal(directory / "readback.sqlite", integrity_key=key), chain)
    assert restored.execute(m.mandateId)["transactionHash"] == chain.actual["hash"]
    assert chain.sent == 1


@pytest.mark.parametrize("mutation", ["ciphertext", "header", "truncated", "wrong-key"])
def test_backup_tampering_never_creates_restore_target(store, mutation):
    directory, key, encryption, journal, _ = store
    target = directory / "encrypted.gfb"
    journal_backup.backup(journal, target, encryption)
    raw = bytearray(target.read_bytes())
    if mutation == "ciphertext":
        raw[-1] ^= 1
    elif mutation == "header":
        raw[len(journal_backup.MAGIC) + 10] ^= 1
    elif mutation == "truncated":
        raw = raw[:30]
    else:
        encryption = os.urandom(32)
    damaged = directory / "damaged.gfb"
    atomic_private_file(damaged, raw)
    with pytest.raises(journal_integrity.JournalFault):
        journal_backup.restore(damaged, directory / "never.sqlite", encryption, key)
    assert not (directory / "never.sqlite").exists()


def test_journal_tampering_schema_empty_missing_and_key_mismatch_fail_closed(store):
    directory, key, _, journal, _ = store
    with pytest.raises(Denied, match="INTEGRITY"):
        Journal(journal.path, integrity_key=os.urandom(32))
    with pytest.raises(Denied, match="ENVIRONMENT"):
        Journal(journal.path, integrity_key=key, environment="operator")
    # An attacker removes a SQLite trigger and edits bytes; HMAC seal still rejects.
    with sqlite3.connect(journal.path) as db:
        db.execute("DROP TRIGGER immutable_events_UPDATE")
        db.execute("UPDATE events SET data='{}'")
    with pytest.raises(Denied, match="INTEGRITY"):
        Journal(journal.path, integrity_key=key)
    empty = directory / "empty.sqlite"
    empty.touch()
    with pytest.raises(Denied, match="MISSING_NO_RECONSTRUCTION"):
        Journal(empty)
    with pytest.raises(Denied, match="MISSING_NO_RECONSTRUCTION"):
        Journal(directory / "missing.sqlite", create=False)
    assert not (directory / "missing.sqlite").exists()
    legacy = directory / "unversioned.sqlite"
    with sqlite3.connect(legacy) as db:
        db.execute("CREATE TABLE historical(data TEXT)")
        db.execute("INSERT INTO historical VALUES('retired fixture only')")
    before = legacy.read_bytes()
    with pytest.raises(Denied, match="SCHEMA_UNSUPPORTED"):
        Journal(legacy)
    assert legacy.read_bytes() == before


def test_backup_targets_are_exclusive_and_older_snapshots_cannot_authorize(store):
    directory, key, encryption, journal, m = store
    journal_backup.backup(journal, directory / "authorized.gfb", encryption)
    chain = Chain(m)
    assert Executor(journal, chain).execute(m.mandateId)["state"] == "PENDING"
    with pytest.raises(FileExistsError):
        journal_backup.backup(journal, directory / "authorized.gfb", encryption)
    journal_backup.restore(directory / "authorized.gfb", directory / "old.sqlite", encryption, key)
    restored = Executor(Journal(directory / "old.sqlite", integrity_key=key), chain)
    with pytest.raises(Denied, match="READBACK_ONLY"):
        restored.execute(m.mandateId)
    with pytest.raises(journal_integrity.JournalFault, match="TARGET_MUST_BE_NEW"):
        journal_backup.restore(directory / "authorized.gfb", journal.path, encryption, key)
    assert chain.sent == 1


def test_concurrent_observations_and_backup_are_consistent(store):
    directory, key, encryption, journal, m = store

    def observe(i):
        with journal.connection() as db:
            journal.event(db, m.mandateId, "PENDING", {"fixtureObservation": i})

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(observe, range(12)))
    assert journal.inspect()["counts"]["events"] == 13
    journal_backup.backup(journal, directory / "concurrent.gfb", encryption)
    memory, facts = journal_backup.read_backup(
        directory / "concurrent.gfb", encryption, key, "fixture"
    )
    memory.close()
    assert facts["counts"]["events"] == 13


def test_private_paths_and_atomic_files_reject_insecure_or_overwritten_state(tmp_path):
    with pytest.raises(PrivateFileError, match="PERSISTENT"):
        operator_location(tmp_path)
    private = private_directory(tmp_path / "private", create=True)
    target = private / "artifact"
    atomic_private_file(target, b"synthetic")
    with pytest.raises(FileExistsError):
        atomic_private_file(target, b"must not replace")
    assert target.read_bytes() == b"synthetic"
    assert not list(private.glob("*.partial"))
    if os.name != "nt":
        private.chmod(0o755)
        with pytest.raises(PrivateFileError, match="MODE"):
            private_directory(private)


def test_backup_during_writes_preserves_a_complete_sealed_snapshot(store):
    directory, key, encryption, journal, m = store

    def write():
        for i in range(10):
            with journal.connection() as db:
                journal.event(db, m.mandateId, "PENDING", {"synthetic": i})

    with ThreadPoolExecutor(max_workers=2) as pool:
        writer = pool.submit(write)
        manifest = journal_backup.backup(journal, directory / "active.gfb", encryption)
        writer.result()
    memory, checked = journal_backup.read_backup(
        directory / "active.gfb", encryption, key, "fixture"
    )
    memory.close()
    assert checked == manifest
    assert 1 <= checked["counts"]["events"] <= 11
    assert journal.inspect()["counts"]["events"] == 11
