# Authentication → workspace → signed registry

This is a backend/contract slice for synthetic testnet development. The web app remains a foundation notice; design approval is still required before production screens. No escrow, evidence ingestion, settlement or AI execution is included.

## Start locally

Use an NTFS checkout on Windows or run `pwsh -File scripts/prepare-windows-dev.ps1` from G:. See README for pinned tools and Git Bash npm postinstall. From the development checkout:

```sh
npm ci
cd backend
uv sync --frozen
cd ..
docker compose up -d db anvil mailpit
docker compose build migrate api worker web
npm run test:contracts
node scripts/deploy-local-registry.mjs
docker compose --env-file .env.local-registry up -d --no-deps migrate api worker web
```

The local fixture deployer refuses any chain other than loopback Anvil 31337. It uses only Anvil's public disposable unlocked account. It deploys AgreementRegistry, a mock token and a local-only, nonfinancial escrow placeholder; `.env.local-registry` contains public addresses/code hash, never a key. The placeholder cannot be used as an Aevum escrow. Do not restart/recreate Anvil between deploying and using these addresses. `up --build` may rebuild/recreate dependencies including Anvil, so build before fixture deployment and use `--no-deps` afterward. After an Anvil reset, redeploy fixtures and use fresh projects; signed project deployments are immutable.

Compose exposes API docs at http://127.0.0.1:8000/docs and the synthetic email inbox at http://127.0.0.1:18025. All ports bind loopback. API requests use `Origin: http://localhost:3000`. Mailpit is a local SMTP sink, not external email delivery. The API refuses hosted-testnet insecure cookies or SMTP without STARTTLS. Hosted SMTP credentials are operator secrets; store them outside Git, never in chat.

## Functional sequence

1. POST `/api/v1/auth/login-request` with email; redeem the one-use code delivered to the local inbox via `/auth/login-verify`. Preserve the returned HttpOnly cookie. GET `/me` returns the CSRF token; send `X-CSRF-Token` for authenticated mutations. Log out revokes the current session.
2. POST `/wallets/challenge` with chainId and a public EOA address. Sign the returned exact EIP-4361-style message locally with the wallet; POST `/wallets/verify` with challengeId, message and signature. Never send a key to the API. Login and binding do not sign financial terms.
3. Create a guild and a project with the lead's verified wallet. Add guild members or targeted project invitees. Only explicit project parties and the lead can see the project; guild administrator status alone grants no access. Use distinct accounts/wallets for one client, 2–5 contributors including lead, and one resolver. The chain project ID is allocated in the client's namespace.
4. The lead freezes a complete manifest with baseVersion `"0"`, version `"1"` and zero prevHash. Copy the exact schema from generated OpenAPI/shared fixtures and use the project's actual addresses. The manifest must include future signing/new-milestone deadlines, sorted contributors/milestones/allocations and integer decimal strings. All parties sign the returned EIP-712 typed data locally, each submitting its own signature.
5. GET the candidate's `/activation` after all signatures. It returns unsigned calldata, chain/to/from/value, simulation and gas estimate. A wallet/relayer broadcasts externally. The registry is permissionless to execute but requires every fixed party's signature, including the resolver.
6. POST `/agreements/{candidateId}/confirm` with the actual transaction hash. Pending is not active. Receipt, confirmations, canonical block, event and registry state must agree before activation is projected. GET project/agreement history exposes confirmed facts.
7. Freeze v2 with baseVersion `"1"`, version `"2"` and prevHash equal to v1's manifestHash. Existing scope and milestone terms remain pinned in this first slice; prospective milestones can be appended. The funded/unfunded adapter and broader amendment flow come with escrow. Old manifests, proofs, signatures and activated versions remain immutable.

An expired signing attempt can be superseded with a fresh candidate UUID at the same next version. Archiving a database row cannot revoke a valid on-chain signature, so unexpired attempts are not casually cancelled. Revoking a wallet link does not rewrite financial parties; it blocks further API signing under that binding. Contract/delegated wallets are unsupported.

## Repeat the real local integration test

With PostgreSQL, Mailpit and Anvil running, from the backend directory:

```powershell
$env:GUILDFLOW_TEST_DATABASE_URL='postgresql+psycopg://guildflow:local_only@127.0.0.1:15432/guildflow'
$env:GUILDFLOW_RUN_CHAIN_E2E='1'
uv run --frozen pytest -q
```

The fixture creates an isolated random PostgreSQL schema, applies real migrations and drops only that schema. The chain E2E deploys fresh local contracts, delivers real SMTP messages, authenticates five synthetic users, verifies wallet/signature ownership, executes v1/v2 with a separate relayer, and confirms real Anvil receipts. Application routing is exercised in-process through ASGI; it is not a browser or hosted-network E2E. Ephemeral signing keys exist only in test process memory. Reports contain public addresses, commitments and local transaction/block hashes, not codes, sessions, keys or email contents.

Do not run simultaneous chain E2E tests against the same Anvil/Mailpit instance. Unit/component tests explicitly use RPC doubles; distinguish them from `registry-e2e.json`. Anvil is ephemeral and its hashes are not Aevum explorer evidence.

## Current operational limits

- Confirmation is an explicit API operation, not a continuously running indexer. Out-of-band activations need reconciliation/import before amendment. Reorg detection fails closed; automatic rollback/reimport is deferred.
- Configured registry code hash and immutable project deployment identify contracts. Foundation health does not certify SMTP, registry finality or payment readiness.
- No Aevum escrow exists yet. Public-chain complete agreement freeze deliberately requires a real escrow target; do not configure a dummy contract to bypass it. Registry-only deployment preparation is independent.
- No funds move through AgreementRegistry. Full acceptance, evidence anchors, funding, claims/refunds, disputes and token conservation remain later slices under specs 05–07/10.
