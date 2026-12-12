"""Authenticated atomic journal backups; every restore is readback-only."""

import hashlib
import json
import os
import sqlite3
from pathlib import Path
from uuid import uuid4

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.core.private_files import atomic_private_file, private_directory, private_file
from app.settlement import journal_integrity as integrity

MAGIC = b"GuildFlowJournalBackup/v1\n"
MAX_BACKUP_BYTES = 32 * 1024 * 1024


class ProtectionKey(bytes):
    def __repr__(self):
        return "<redacted protection key>"


def protection_key(path):
    private_directory(Path(path).parent, operator=True)
    key = private_file(path).read_bytes()
    if len(key) != 32:
        raise integrity.JournalFault("JOURNAL_PROTECTION_KEY_REQUIRED")
    return ProtectionKey(key)


def backup(journal, destination, encryption_key):
    if len(encryption_key) != 32:
        raise integrity.JournalFault("BACKUP_KEY_REQUIRED")
    target = Path(destination)
    private_directory(target.parent, operator=journal.environment == "operator")
    with journal.connection() as source:
        memory = sqlite3.connect(":memory:", isolation_level=None)
        try:
            source.backup(memory)  # consistent WAL-inclusive snapshot, no plaintext temp file
            memory.row_factory = sqlite3.Row
            facts = integrity.verify(memory, journal.integrity_key, journal.environment)
            # SQLite documents this conversion for WAL snapshots deserialized in RAM:
            # https://www.sqlite.org/c3ref/deserialize.html
            # backup() includes committed WAL pages; only format flags are normalized.
            image = bytearray(memory.serialize())
            image[18:20] = b"\x01\x01"
            plain = bytes(image)
        finally:
            memory.close()
    if len(plain) > MAX_BACKUP_BYTES:
        raise integrity.JournalFault("BACKUP_RESOURCE_LIMIT")
    manifest = {
        "formatVersion": 1,
        "backupId": str(uuid4()),
        **facts,
        "plaintextBytes": len(plain),
        "plaintextHash": hashlib.sha256(plain).hexdigest(),
    }
    header = integrity.canonical(manifest)
    nonce = os.urandom(12)
    sealed = AESGCM(encryption_key).encrypt(nonce, plain, MAGIC + header)
    atomic_private_file(target, MAGIC + len(header).to_bytes(4, "big") + header + nonce + sealed)
    private_file(target)
    return manifest


def read_backup(path, encryption_key, integrity_key, environment):
    target = private_file(path)
    if target.stat().st_size > MAX_BACKUP_BYTES + 65536:
        raise integrity.JournalFault("BACKUP_RESOURCE_LIMIT")
    body = target.read_bytes()
    memory = None
    try:
        if not body.startswith(MAGIC) or len(encryption_key) != 32:
            raise integrity.JournalFault("BACKUP_FORMAT_INVALID")
        length = int.from_bytes(body[len(MAGIC) : len(MAGIC) + 4], "big")
        if not 1 <= length <= 32768:
            raise integrity.JournalFault("BACKUP_FORMAT_INVALID")
        begin = len(MAGIC) + 4
        header = body[begin : begin + length]
        manifest = json.loads(header)
        position = begin + length
        plain = AESGCM(encryption_key).decrypt(
            body[position : position + 12], body[position + 12 :], MAGIC + header
        )
        if (
            manifest["formatVersion"] != 1
            or len(plain) != manifest["plaintextBytes"]
            or hashlib.sha256(plain).hexdigest() != manifest["plaintextHash"]
        ):
            raise integrity.JournalFault("BACKUP_INTEGRITY_FAILED")
        memory = sqlite3.connect(":memory:", isolation_level=None)
        memory.deserialize(plain)
        memory.row_factory = sqlite3.Row
        facts = integrity.verify(memory, integrity_key, environment)
        for key in ["journalId", "schemaVersion", "environment", "root", "stateHash", "counts"]:
            if facts[key] != manifest[key]:
                raise integrity.JournalFault("BACKUP_INTEGRITY_FAILED")
        return memory, manifest
    except (InvalidTag, ValueError, KeyError, sqlite3.DatabaseError):
        if memory:
            memory.close()
        raise integrity.JournalFault("BACKUP_VERIFICATION_FAILED") from None
    except Exception:
        if memory:
            memory.close()
        raise


def restore(path, destination, encryption_key, integrity_key, environment="fixture"):
    target = Path(destination)
    private_directory(target.parent, operator=environment == "operator")
    if target.exists() or target.is_symlink():
        raise integrity.JournalFault("RESTORE_TARGET_MUST_BE_NEW")
    memory, manifest = read_backup(path, encryption_key, integrity_key, environment)
    try:
        memory.execute("BEGIN IMMEDIATE")
        memory.execute(
            "INSERT INTO recoveries VALUES(?,?,?)",
            (str(uuid4()), manifest["root"], "READBACK_ONLY"),
        )
        integrity.seal(memory, integrity_key)
        memory.execute("COMMIT")
        facts = integrity.verify(memory, integrity_key, environment)
        atomic_private_file(target, memory.serialize())
        private_file(target)
        return {"state": "RESTORED_READBACK_ONLY", "sourceBackupId": manifest["backupId"], **facts}
    finally:
        memory.close()
