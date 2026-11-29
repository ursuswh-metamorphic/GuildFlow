# Evidence and protected settlement walkthrough

This slice uses synthetic data on Anvil. Production UI is gated. The API never accepts wallet private keys or signs/broadcasts financial transactions. Complete public Aevum payment acceptance is still open; [deployment workflow](AEVUM_DEPLOYMENT.md) describes owner-controlled signing and faucet requirements.

## Local setup

Use the documented NTFS/Linux development checkout with frozen npm/uv dependencies. Start PostgreSQL, Anvil and Mailpit before integration tests. On Windows G: exFAT, use the existing dedicated NTFS staging copy for dependencies/builds. Keep source files synchronized before testing; do not overwrite newer source with stale stage files.

Build the new API images **before** local fixture deployment. On the source checkout:

```powershell
docker compose build migrate api worker
```

In the dependency-equipped checkout, compile and deploy the actual local suite:

```powershell
npm run test:contracts
node scripts/deploy-local-registry.mjs
node scripts/configure-local-evidence.mjs
```

The deployer requires loopback RPC and chain 31337. It creates real local AgreementRegistry, MOCK token, EvidenceRegistry with zero operator and MilestoneEscrow, records receipts/code hashes and writes public `.env.local-registry`. It uses unlocked local accounts only. No official tUSD8 or public gas is spent. The evidence helper writes a random 32-byte base64 encryption key to ignored `.env.local-evidence`, refuses overwrite and prints no key. Preserve this key with the local encrypted database; replacing it makes old snapshots unreadable. On Windows protect the local file with an appropriate private ACL; production uses managed secret configuration and backups.

Copy only public `.env.local-registry` back to the source checkout if using staging, and generate the local evidence key in the checkout that starts Compose. Then:

```powershell
docker compose --env-file .env.local-registry --env-file .env.local-evidence up -d --no-deps migrate api worker
```

Migration head is `0005`. Do not rebuild/recreate Anvil after deploying: its state is ephemeral. Health readiness checks foundation dependencies, not complete payment readiness. Old projects created against a placeholder or different immutable deployment are historical; create a new project for the real suite rather than rewriting frozen identity.

## API flow

1. Use SMTP login, wallet challenge/binding and explicit guild/project parties from [registry walkthrough](REGISTRY_VERTICAL_SLICE.md). Local Mailpit captures synthetic mail. Every mutation uses the exact Origin and authenticated CSRF token. Lead, client, contributors and resolver remain distinct eligible wallets.
2. Author immutable milestone revisions and assigned tasks through generated OpenAPI. Freeze the complete manifest with current deployment addresses; collect all party signatures, prepare unsigned activation, broadcast from a local wallet and confirm the actual receipt. Task drafts are not silently substituted into signed terms.
3. Client prepares APPROVE_TOKEN for the exact milestone budget, then FUND with the active-version proof. Wallet broadcasts each request. Attach the actual hash to the actor's intent and poll until CONFIRMED. Rejected, unknown, pending, reverted or reorged hashes never count as funding.
4. Record own-task text evidence or import an authorized GitHub PR. Build a batch of 1–100 immutable records with the same project/milestone/contributor. Prepare ANCHOR, broadcast/confirm, then SUBMIT that exact scoped root from the payee before the signed submission deadline. Anchors alone cannot release funds.
5. Client may ACCEPT. Client or that payee may DISPUTE within signed windows. A dispute affects only its tranche. Draft canonical reason/decision documents separately; fixed resolver may RESOLVE with award between zero and the tranche amount. Drafting a document does not transact. CLAIM pays fixed recipients only after challenge eligibility or resolution.
6. TIMEOUT implements signed rules: missed submission refunds the client, silent review materializes deterministic acceptance, absent resolver fixes the signed fallback split. A separate CLAIM transfers after deemed acceptance/resolution. Exact deadlines use the contract's strict-before/at-or-after boundaries; local tests advance Anvil time only.
7. Read `/projects/{p}/settlement` for verified confirmed state, not task status or proposal tally. An amendment preserves funded milestone bodies forever, including settled obligations; revise only unfunded/new work. Funding after freeze is rechecked at signatures/activation preparation.

Exact transaction fields are in `packages/shared/openapi.json` and generated `api.d.ts`; contracts' generated ABIs are authoritative. All amounts are integer base-unit strings. Do not treat example or simulated addresses as deployed identities.

## GitHub App setup and provenance

Historical slice: live App installation was not performed then. Phase 3 now verifies the owner-approved App; see PHASE_3_OWNER_ACTIONS.md for current setup. The owner must configure an authorized GitHub App and permit selected repositories. Use repository Metadata and Pull requests **read-only**; Contents access is not needed by this collector, subscribe to pull_request and installation/repository removal events, configure the exact OAuth callback and an accessible HTTPS webhook endpoint. This collector does not request write permission. GitHub's [installation authentication](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/authenticating-as-a-github-app-installation), [user authentication](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/authenticating-as-a-user-with-a-github-app) and [webhook signature guidance](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries) describe the upstream mechanisms.

Supply operator secrets through environment/secret management: App ID/slug, PEM App key, client ID/secret, at least 32-character webhook secret, callback URL and evidence-encryption key. Compose forwards these settings; credentials are absent by default. Never send keys/secrets in chat, commit them or print container environment. `GUILDFLOW_GITHUB_CALLBACK_URL` must match the App setting; HTTPS is required outside explicit loopback local development. Do not expose Mailpit or local database ports publicly.

The lead authorizes exact installation/repository IDs through OAuth; each contributor separately links their numeric GitHub identity. Imports require the contributor's own assigned task. Source verification matches the read-back PR author's numeric ID to that authenticated mapping. An unmatched author stays RECORDED; PR text/commit emails do not prove identity, quality or acceptance. Signed webhooks are durable, deduplicated and independently read back by the worker with bounded retries. Disconnect stops future imports while preserving historical commitments.

## Independent verification and export

Download the authorized proof response as JSON. Offline integrity verification:

```powershell
node scripts/verify-evidence.mjs --file proof.json
```

For actual anchoring also supply trusted deployment values obtained independently from confirmed manifests:

```powershell
node scripts/verify-evidence.mjs --file proof.json --rpc TRUSTED_RPC_URL --chain-id CHAIN_ID --registry EVIDENCE_ADDRESS --registry-code-hash EVIDENCE_RUNTIME_HASH
```

Inspect the verifier's integrity/anchor results separately. It recomputes schema/canonical bytes/hash/double leaf/proof/scope and verifies a matching real receipt, calldata, event, canonical depth and isAnchored state. It does not attest to authorship/quality or reauthenticate an exported GitHub identity claim. Root/hash metadata alone is insufficient.

Project evidence/export provides a bounded private ZIP of agreements/signatures, proposals/votes, dispute documents, batches/proofs and API-observed chain facts. Snapshots are omitted explicitly unless `includeSnapshots=true`; total snapshots are capped at 10 MB. Independent complete history requires querying the configured chain because external transactions are not continuously indexed yet. Reorged anchors fail closed for manual reconciliation.

## Reproduce local verification

```powershell
npm run test:contracts
npm test
npm run format:check
npm run check:generated
npm run typecheck
npm run build
npm run test:design
npm audit --audit-level=moderate
cd backend
uv sync --frozen
uv run --frozen ruff check .
uv run --frozen ruff format --check .
$env:GUILDFLOW_TEST_DATABASE_URL='postgresql+psycopg://guildflow:local_only@127.0.0.1:15432/guildflow'
$env:GUILDFLOW_RUN_CHAIN_E2E='1'
uv run --frozen pytest -q
```

Tests migrate/drop only owned random database schemas. The payment E2E uses actual SMTP, PostgreSQL and Anvil with ephemeral synthetic signers, and a labeled GitHub HTTP fixture. It records actual local receipts, proof and balances in docs/testing. Source fixtures are never presented as live GitHub verification. UI browser tests cover existing design explorations only, without approving a visual direction.

Remaining operational limits: no public Aevum receipts, no live App permission smoke, no continuous external-event indexer/automatic reorg recovery, no production retention/erasure/access audit/scanner/key rotation. Uploads are deliberately limited to 64 KiB UTF-8 text/plain and source snapshots to 256 KiB. Use synthetic data only until those controls and independent contract review are complete.
