"""Explicit operator entry point for the reviewed isolated Anvil claim prototype.

Grant signatures are prepared by the authorized local principal, never the model.
There is no wallet import, key/password argument, funding or replacement command.
"""

import argparse
import json
from pathlib import Path
from uuid import UUID

from app.settlement.executor import Denied, Executor, Journal, LocalRPC, Mandate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["register", "execute", "reconcile", "revoke"])
    parser.add_argument("--journal", type=Path, required=True)
    parser.add_argument("--rpc", required=True)
    parser.add_argument("--mandate-id", type=UUID)
    parser.add_argument("--signed-document", type=Path)
    parser.add_argument("--protection-key-file", type=Path, required=True)
    parser.add_argument("--initialize-new-journal", action="store_true")
    parser.add_argument("--owner-authorized-isolated-local", action="store_true")
    args = parser.parse_args()
    if not args.owner_authorized_isolated_local:
        parser.error("Explicit isolated-local mandate authorization required")
    # Never silently recreate a missing execution journal or its parent directory.
    if not args.journal.parent.is_dir() or (
        args.action != "register" and not args.journal.is_file()
    ):
        parser.error("Use the existing durable isolated-local journal")
    rpc = LocalRPC(args.rpc)
    journal = Journal.operator(
        args.journal,
        args.protection_key_file,
        create=args.action == "register" and args.initialize_new_journal,
    )
    executor = Executor(journal, rpc)
    try:
        if args.action == "register":
            if not args.signed_document:
                parser.error("A locally reviewed signed mandate file is required")
            document = json.loads(args.signed_document.read_text())
            mandate = Mandate.model_validate(document["mandate"])
            executor.local(mandate)
            journal.register(mandate, document["signature"])
            result = {"state": "AUTHORIZED", "mandateId": str(mandate.mandateId)}
        elif args.action == "revoke":
            if not args.mandate_id or not args.signed_document:
                parser.error("Mandate ID and local principal-signed revocation file required")
            journal.revoke(
                args.mandate_id, json.loads(args.signed_document.read_text())["signature"]
            )
            result = {"state": "REVOKED", "mandateId": str(args.mandate_id)}
        else:
            if not args.mandate_id:
                parser.error("Mandate ID required")
            result = getattr(executor, args.action)(args.mandate_id)
        print(json.dumps(result))
    except Denied as exc:
        print(json.dumps({"state": "DENIED", "code": str(exc)}))
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
