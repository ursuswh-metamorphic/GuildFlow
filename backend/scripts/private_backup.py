"""Local encrypted PostgreSQL/evidence-key archive. Restore only into labelled synthetic DB."""

import argparse
import base64
import hashlib
import io
import json
import os
import subprocess
import zipfile
from datetime import UTC, datetime
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.core.private_files import atomic_private_file, private_directory, private_file
from app.settlement.journal_backup import protection_key

MAGIC = b"GuildFlowPrivateBackup/v1\n"
LIMIT = 64 * 1024 * 1024
SOURCE = "guildflow-foundation-db-1"


def command(arguments, data=None):
    result = subprocess.run(arguments, input=data, capture_output=True, timeout=120)
    if result.returncode:
        raise RuntimeError("BACKUP_DATABASE_COMMAND_FAILED")  # never emit DB bodies/credentials
    if len(result.stdout) > LIMIT:
        raise RuntimeError("BACKUP_RESOURCE_LIMIT")
    return result.stdout


def pack(dump, evidence_key, *, source=SOURCE):
    if len(dump) > LIMIT or len(base64.b64decode(evidence_key, validate=True)) != 32:
        raise ValueError("INVALID_BACKUP_INPUT")
    manifest = {
        "formatVersion": 1,
        "createdAt": datetime.now(UTC).isoformat(),
        "dumpSha256": hashlib.sha256(dump).hexdigest(),
        "dumpBytes": len(dump),
        "evidenceKeyIncluded": True,
        "source": source,
    }
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
        archive.writestr("database.dump", dump)
        archive.writestr("evidence.key", evidence_key)
        archive.writestr("manifest.json", json.dumps(manifest, sort_keys=True))
    return buffer.getvalue(), manifest


def seal(body, key):
    nonce = os.urandom(12)
    return MAGIC + nonce + AESGCM(key).encrypt(nonce, body, MAGIC)


def unseal(body, key):
    if not body.startswith(MAGIC) or len(body) > LIMIT + 65536:
        raise ValueError("INVALID_BACKUP_ARCHIVE")
    start = len(MAGIC)
    plain = AESGCM(key).decrypt(body[start : start + 12], body[start + 12 :], MAGIC)
    with zipfile.ZipFile(io.BytesIO(plain)) as archive:
        if (
            set(archive.namelist()) != {"database.dump", "evidence.key", "manifest.json"}
            or len(archive.infolist()) != 3
            or sum(item.file_size for item in archive.infolist()) > LIMIT + 32768
        ):
            raise ValueError("INVALID_BACKUP_MEMBERS")
        dump, evidence = archive.read("database.dump"), archive.read("evidence.key")
        manifest = json.loads(archive.read("manifest.json"))
    if (
        manifest["formatVersion"] != 1
        or manifest["dumpBytes"] != len(dump)
        or manifest["dumpSha256"] != hashlib.sha256(dump).hexdigest()
        or len(base64.b64decode(evidence, validate=True)) != 32
    ):
        raise ValueError("BACKUP_DIGEST_MISMATCH")
    return dump, evidence, manifest


def restore_target(container):
    if not container.startswith("guildflow-restore-synthetic-"):
        raise ValueError("SYNTHETIC_RESTORE_TARGET_REQUIRED")
    inspection = json.loads(command(["docker", "inspect", container]))[0]
    if inspection["Config"].get("Labels", {}).get("guildflow.purpose") != "synthetic-restore":
        raise ValueError("SYNTHETIC_RESTORE_TARGET_REQUIRED")
    count = command(
        [
            "docker",
            "exec",
            container,
            "psql",
            "-U",
            "guildflow_restore",
            "-d",
            "guildflow_restore",
            "-At",
            "-c",
            "SELECT count(*) FROM information_schema.tables WHERE table_schema='public'",
        ]
    ).strip()
    if count != b"0":
        raise ValueError("RESTORE_TARGET_MUST_BE_EMPTY")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["create", "verify", "restore"])
    parser.add_argument("--private-directory", type=Path, required=True)
    parser.add_argument("--archive-name", default="retained-postgres.gfb")
    parser.add_argument("--evidence-config", type=Path)
    parser.add_argument("--target-container")
    args = parser.parse_args()
    try:
        root = private_directory(
            args.private_directory, create=args.action == "create", operator=True
        )
        if Path(args.archive_name).name != args.archive_name or not args.archive_name.endswith(
            ".gfb"
        ):
            raise ValueError("ARCHIVE_BASENAME_REQUIRED")
        target, key_file = root / args.archive_name, root / "archive.key"
        if args.action == "create":
            if any(root.iterdir()):
                raise ValueError("NEW_EMPTY_PRIVATE_DIRECTORY_REQUIRED")
            if not args.evidence_config:
                raise ValueError("EXISTING_EVIDENCE_KEY_CONFIGURATION_REQUIRED")
            entries = [
                line.partition("=")[2].strip().strip('"').strip("'")
                for line in args.evidence_config.read_text().splitlines()
                if line.startswith("GUILDFLOW_EVIDENCE_ENCRYPTION_KEY=")
            ]
            if len(entries) != 1:
                raise ValueError("EXISTING_EVIDENCE_KEY_CONFIGURATION_REQUIRED")
            size = int(
                command(
                    [
                        "docker",
                        "exec",
                        SOURCE,
                        "psql",
                        "-U",
                        "guildflow",
                        "-d",
                        "guildflow",
                        "-At",
                        "-c",
                        "SELECT pg_database_size(current_database())",
                    ]
                ).strip()
            )
            if size > LIMIT:
                raise ValueError("BACKUP_RESOURCE_LIMIT")
            dump = command(
                [
                    "docker",
                    "exec",
                    SOURCE,
                    "pg_dump",
                    "-U",
                    "guildflow",
                    "-d",
                    "guildflow",
                    "--format=custom",
                    "--no-owner",
                    "--no-acl",
                ]
            )
            body, manifest = pack(dump, entries[0].encode())
            atomic_private_file(key_file, os.urandom(32))
            key = protection_key(key_file)
            atomic_private_file(target, seal(body, key))
            unseal(private_file(target).read_bytes(), key)
        else:
            target = private_file(target)
            if target.stat().st_size > LIMIT + 65536:
                raise ValueError("BACKUP_RESOURCE_LIMIT")
            dump, _, manifest = unseal(target.read_bytes(), protection_key(key_file))
            if args.action == "restore":
                if not args.target_container:
                    raise ValueError("SYNTHETIC_RESTORE_TARGET_REQUIRED")
                restore_target(args.target_container)
                command(
                    [
                        "docker",
                        "exec",
                        "-i",
                        args.target_container,
                        "pg_restore",
                        "-U",
                        "guildflow_restore",
                        "-d",
                        "guildflow_restore",
                        "--no-owner",
                        "--no-acl",
                        "--exit-on-error",
                        "--single-transaction",
                    ],
                    dump,
                )
        print(
            json.dumps(
                {
                    "state": args.action.upper() + "_VERIFIED",
                    **manifest,
                    "offHostTransfers": 0,
                    "sourceMutations": 0,
                }
            )
        )
    except Exception as exc:
        code = str(exc)
        print(
            json.dumps(
                {
                    "state": "STOPPED",
                    "code": code if code.isupper() and len(code) < 80 else type(exc).__name__,
                }
            )
        )
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
