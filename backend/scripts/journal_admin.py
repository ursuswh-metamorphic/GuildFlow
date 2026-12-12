"""Offline journal custody. No RPC, wallet import, signing or execution commands."""

import argparse
import json
import os
from pathlib import Path

from app.core.private_files import PrivateFileError, atomic_private_file, private_directory
from app.settlement.executor import Denied, Journal
from app.settlement.journal_backup import backup, protection_key, read_backup, restore
from app.settlement.journal_integrity import JournalFault


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["initialize", "inspect", "backup", "verify", "restore"])
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--new-restored-journal", type=Path)
    args = parser.parse_args()
    try:
        root = private_directory(args.directory, create=args.action == "initialize", operator=True)
        integrity_path, encryption_path = root / "integrity.key", root / "backup.key"
        journal_path = root / "execution.sqlite"
        if args.action == "initialize":
            if any(root.iterdir()):
                raise JournalFault("INITIALIZE_REQUIRES_EMPTY_NEW_DIRECTORY")
            atomic_private_file(integrity_path, os.urandom(32))
            atomic_private_file(encryption_path, os.urandom(32))
            result = Journal.operator(journal_path, integrity_path, create=True).inspect()
        elif args.action == "inspect":
            result = Journal.operator(journal_path, integrity_path).inspect()
        else:
            if args.archive is None:
                raise JournalFault("ARCHIVE_PATH_REQUIRED")
            encryption, integrity = protection_key(encryption_path), protection_key(integrity_path)
            if args.action == "backup":
                result = backup(
                    Journal.operator(journal_path, integrity_path), args.archive, encryption
                )
            elif args.action == "verify":
                memory, result = read_backup(args.archive, encryption, integrity, "operator")
                memory.close()
            else:
                if args.new_restored_journal is None:
                    raise JournalFault("NEW_RESTORE_PATH_REQUIRED")
                result = restore(
                    args.archive, args.new_restored_journal, encryption, integrity, "operator"
                )
        print(json.dumps(result, sort_keys=True))
    except (PrivateFileError, Denied, JournalFault) as exc:
        print(json.dumps({"state": "DENIED", "code": str(exc)}))
        raise SystemExit(1) from None
    except OSError:
        print(json.dumps({"state": "DENIED", "code": "PRIVATE_STORAGE_UNAVAILABLE"}))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
