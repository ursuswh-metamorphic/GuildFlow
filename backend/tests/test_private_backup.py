"""Synthetic archive inputs only, no owner data or Docker calls."""

import base64

import pytest
from cryptography.exceptions import InvalidTag

from scripts.private_backup import pack, restore_target, seal, unseal


def test_encrypted_archive_preserves_dump_key_and_authenticated_manifest():
    evidence = base64.b64encode(b"s" * 32)
    body, manifest = pack(b"SYNTHETIC_PGDUMP_ONLY", evidence)
    key = b"b" * 32
    encrypted = seal(body, key)
    assert b"SYNTHETIC" not in encrypted and evidence not in encrypted
    dump, restored, checked = unseal(encrypted, key)
    assert dump == b"SYNTHETIC_PGDUMP_ONLY" and restored == evidence and checked == manifest
    with pytest.raises(InvalidTag):
        unseal(encrypted, b"x" * 32)
    with pytest.raises(InvalidTag):
        unseal(encrypted[:-1] + bytes([encrypted[-1] ^ 1]), key)


def test_original_database_cannot_be_a_restore_target():
    for target in [
        "guildflow-foundation-db-1",
        "postgres",
        "guildflow-remaining-synthetic-db-20261212",
    ]:
        with pytest.raises(ValueError, match="SYNTHETIC_RESTORE_TARGET_REQUIRED"):
            restore_target(target)


def test_invalid_archive_shape_and_key_fail_closed():
    with pytest.raises(ValueError):
        pack(b"SYNTHETIC", b"not-a-key")
    with pytest.raises(ValueError):
        unseal(b"wrong-format", b"x" * 32)
