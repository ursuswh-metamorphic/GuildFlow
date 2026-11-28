# GuildFlow

GitHub repository: [ursuswh-metamorphic/GuildFlow](https://github.com/ursuswh-metamorphic/GuildFlow).

Testnet collaboration infrastructure: **Agreement → Task → Evidence → Acceptance → Settlement**.
Foundation plus the first backend/registry vertical slice. No production financial service, mainnet, fees or real funds. The full app is not implemented.

## Review first

- [Current status](docs/STATUS.md), [approved C01/D01 ADR](docs/architecture/adr/0001-agreement-candidates-and-previous-hash.md), [actual tests](docs/testing/RESULTS.md).
- [Functional slice walkthrough](docs/operations/REGISTRY_VERTICAL_SLICE.md), [Aevum deployment workflow and wallet requirements](docs/operations/AEVUM_DEPLOYMENT.md).
- [Three design concepts](docs/design/CONCEPTS.md), [15-source reference matrix](docs/design/REFERENCE_MATRIX.md), [draft DESIGN.md](DESIGN.md).
- [Official Aevum verification](docs/research/AEVUM_VERIFICATION.md). Live RPC/token checks and registry constructor simulation succeeded; **no Aevum transaction sent**.

Production UI waits for an explicit direction selection and approved DESIGN.md. The editable concepts are synthetic, local-only review artifacts. Run `node scripts/serve-design.mjs` and visit http://127.0.0.1:4173, or open docs/design/exploration/index.html.

## Local environment

Verified tools: Node 22.14.0/npm 10.9.2, Python 3.12.2, uv 0.13.7, Docker Desktop engine 29.2.1; pinned Foundry 1.7.1, Solidity 0.8.30 / Paris and OpenZeppelin 5.4.0. Aevum's MCOPY incompatibility and dependency decision are recorded in ADR 0003. Exact npm/uv dependencies and immutable CI action references are committed.

**Windows G: is exFAT. npm workspace links require NTFS.** Keep source here, prepare a dedicated local development copy using:

```powershell
pwsh -File .\scripts\prepare-windows-dev.ps1
```

This copies project source to `$env:TEMP\GuildFlow-phase0-20261129` without deleting source files, then installs locked dependencies using Git Bash for Foundry's POSIX postinstall (`npm ci` refreshes that copy’s dependency directory). Intentional source changes and generated/QA outputs must be copied back to G:. Prefer a normal NTFS Git checkout for ongoing work. Do not put keys in either location.

On NTFS/Linux/macOS from the repo root:

```sh
npm ci
cd backend
uv sync --frozen
cd ..
```

On Windows use `npm ci --script-shell "C:\Program Files\Git\bin\bash.exe"`. No MCP installation is needed.

## Run foundation stack

```sh
docker compose up -d --build
docker compose --profile storage up -d --build objects
node scripts/smoke-compose.mjs
```

| Service | Local address / purpose |
|---|---|
| Web | http://127.0.0.1:3000 — foundation notice, no production screens |
| API | http://127.0.0.1:8000/docs — authentication, wallet, workspace, agreement and health routes |
| PostgreSQL | 127.0.0.1:15432 — local-only credentials in Compose/.env.example |
| Anvil | http://127.0.0.1:8545 — chain 31337, public disposable test accounts |
| Mailpit | http://127.0.0.1:18025 inbox; SMTP :11025 — synthetic local email |
| Private S3 (optional) | http://127.0.0.1:19000; console :19001 |

API readiness requires DB, fresh worker heartbeat, expected RPC chain and fresh latest block. It reflects **foundation dependencies**, not email delivery, payment readiness or finality. Worker is heartbeat-only, not an ingestion/indexer queue. Ports are loopback-bound; Compose credentials are deliberately public local examples.

For signed-registry operations, first run `docker compose build migrate api worker`, then compile contracts and run `node scripts/deploy-local-registry.mjs`. Start the rebuilt API with `docker compose --env-file .env.local-registry up -d --no-deps migrate api worker` while DB/Anvil/Mailpit are running. Avoid `up --build` after deploying fixtures: it can rebuild/recreate ephemeral Anvil and discard them. The deployer creates an actual local registry plus a mock token and explicitly nonfinancial local escrow placeholder. See the slice walkthrough for email login, wallet binding, five-party signatures and v1/v2 confirmation. No private key is accepted by the API.

Official MinIO Docker Hub/Quay images were inaccessible. Optional storage builds a pinned official source commit (see Dockerfile/NOTICE); build can take several minutes and needs network. It is for synthetic local data only. Encryption-at-rest, evidence retention/scan policy and production S3 selection remain future work.

Stop without deleting data: `docker compose --profile storage down`. Anvil state is ephemeral. Do not run volume-removal commands unless you intend to discard local data.

## Verify and regenerate

Run from the NTFS development copy (or supported checkout):

```sh
npm test
npm run test:contracts
npm run format:check
npm run check:generated
npm run typecheck
npm run build
npm run test:design
npm audit --audit-level=moderate
cd backend
uv run --frozen ruff check .
uv run --frozen ruff format --check .
uv run --frozen alembic upgrade head
uv run --frozen pytest -q
uv run --frozen python -m scripts.smoke_storage
```

Set `GUILDFLOW_TEST_DATABASE_URL` to the local database URL from .env.example to enable PostgreSQL integration tests; absent that variable they are explicitly skipped. Set `GUILDFLOW_RUN_CHAIN_E2E=1` with Anvil and Mailpit running for the actual SMTP/PostgreSQL/Anvil registry E2E. Tests migrate isolated random database schemas and remove only their own schemas. Python uses GUILDFLOW_ environment variables; `.env.example` is documentation, not automatically loaded. Private-S3 smoke uses its own random synthetic bucket, verifies an authenticated round trip and anonymous 403, then removes only that bucket.

`npm run smoke:anvil` deploys a local MOCK ERC20 and checks 72/63/45 transfers using unlocked Anvil accounts. It refuses non-31337 chains. It is **not escrow or Aevum acceptance**. Run it on a fresh local chain, since its fixture expects initially zero recipient token balances.

`npm run smoke:aevum` is read-only: official RPC chain/code/decimals and current block. `npm run aevum:preflight` also simulates full registry creation. `aevum:prepare` emits an unsigned deployment for a public EOA address; `aevum:record` verifies a later actual receipt. These scripts cannot sign or broadcast. Actual Aevum deployment/funding/anchor/payout/dispute remain open; dedicated user-controlled test wallets and faucet tQDAY are required, and tUSD8 is needed for later funding.

Schema/fixture generation order: [shared artifact plan](docs/architecture/SHARED_ARTIFACTS.md). No hand-written duplicate API types; registry and test-only ABIs come from Solidity artifacts. The user-supplied repository is configured as `origin`; the review branch is `foundation/phase-0`. Publication and CI verification status are recorded in [STATUS.md](docs/STATUS.md). The owner authorizes pushing new code after each completed work turn, following the checks and reporting rules in AGENTS.md.

## Scope and limitations

Implemented: SMTP one-use authentication, wallet binding, guild/project membership and ACL, immutable manifest/signature collection, AgreementRegistry activation/versioning/replay protection and actual local v1/v2 integration. C01/D01 are approved and resolved. Existing terms remain conservatively pinned until an escrow funded-snapshot adapter exists. No escrow, evidence ingestion/indexer, settlement, disputes, AI features or production UI is implemented. Complete TC01–21 are not satisfied by these component counts. No proof of authorship/quality, guaranteed fairness, legal enforceability or production security is claimed. See the full [01–13 specs](docs) and [AGENTS.md](AGENTS.md).

The existing GitHub repository was supplied by the owner. No registration, deployment, submission or source license has been created on the owner's behalf. Third-party notices: [NOTICE.md](NOTICE.md).
