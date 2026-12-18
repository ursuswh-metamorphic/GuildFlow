# Local encrypted backup and isolated restore

## CI-only synthetic drill · 18 December 2026

[Current acceptance evidence](../FINAL_PRODUCT_ACCEPTANCE.md) covers migration 0017. The test runner obtains its own PostgreSQL service ID from GitHub Actions. It restores a disposable test schema into a fresh database inside that service. Do not point this helper at a retained container. The operator procedure below is independent.

## Retained installation drill

12 December2026: actual retained PostgreSQL backup is encrypted under a new32-byte data-protection key in a private NTFS directory outside Git/TEMP. This is not a wallet key. The authenticated AES-GCM archive includes a custom-format `pg_dump` and the matching existing evidence decryption key. The database dump/key never pass through plaintext temporary files or shell arguments. Archive publication is exclusive and atomic; existing archives/keys are not overwritten. Local sizes are bounded64MiB. No off-host transfer occurred.

Use the locked Python environment from `backend`: `python -m scripts.private_backup create --private-directory <new-private-directory> --evidence-config <existing-local-evidence-config>`, then `verify --private-directory <same-directory>`. Create requires a new empty private directory and reads only the retained `guildflow-foundation-db-1`. An interrupted directory is not silently recreated or assigned replacement keys.

Restore requires a **new empty** PostgreSQL container named `guildflow-restore-synthetic-*` with label `guildflow.purpose=synthetic-restore` and database/user `guildflow_restore`. `restore --private-directory <same-directory> --target-container <that-container>` verifies authenticated contents and uses a single-transaction restore without DROP/CLEAN. The original database/container and arbitrary targets are structurally refused. The restored database contains private data; keep it local with no app/worker/SMTP/provider attached, then retire it under an approved retention policy. Never expose its port publicly.

Actual drill: [evidence](../testing/remaining-backup-restore.json).1,197,245 dump bytes; original/restored migration0011 and all8 critical table count/digests match the existing baseline. All15 restored encrypted snapshots decrypt under the archived original key and match their immutable content hashes. Original database writes0, owner-keystore access0, external transfers0. This confirms local recovery, not off-host disaster recovery or independently audited security. Keys and archives share restricted local custody; losing the host/storage still requires an owner-approved external retention/key-custody arrangement.

Executor journals use a separate format/key/domain and always restore readback-only: [procedure](EXECUTOR_JOURNAL_CUSTODY.md). Do not reconstruct the deleted retired grant. A PostgreSQL backup does not recreate missing executor authorization.

Eight backup/secret-file/probe tests passed in0.09s with one existing deprecation warning. Initial synthetic Windows certificate URI test failed because mixed path separators differed from the exact expected path; corrected encoded URI passed. Archive tampering/wrong key/original restore targets fail closed. No actual hosted TLS certificate or SMTP delivery is claimed by those configuration tests.
