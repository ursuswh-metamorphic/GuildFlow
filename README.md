# GuildFlow

Phase 4 adds advisory agreement intelligence inside Modern Guild: project-scoped discussion, source-grounded requirement candidates, temporal obligation/evidence graphs, scope impacts, separate mediation decisions and human-reviewed proposals. AI is disabled until an owner configures a compatible structured-output provider; it has no signing, voting or settlement authority. See [architecture/configuration](docs/ai/ARCHITECTURE.md), [pinned research mapping](docs/ai/UPSTREAM_RESEARCH_ANALYSIS.md), [actual evaluation status](docs/ai/EVALUATION_RESULTS.md) and [current implementation status](docs/STATUS.md). Earlier P1 deferrals below describe historical checkpoints, not this explicit Phase 4 authorization.

Phase 4 initial verification: 253 Python / 69 Node / 50 Solidity / 37 design tests passed; six responsive AI UI checks passed with labelled render fixtures. [Implementation evidence](docs/testing/PHASE_4_RESULTS.md). The subsequent owner-approved Groq Free Plan run used 11 requests and exposed real source/grounding/context/provider failures; the final single-source diagnostic passed, but full live-model acceptance remains blocked. [Actual outcomes and latest checks](docs/testing/GROQ_LIVE_RESULTS.md). Local review uses **http://localhost:3001**. Groq execution is paused after the authorized allowance; [private setup and operational limits](docs/ai/GROQ_SETUP.md). No complete model benchmark is claimed.

GitHub repository: [ursuswh-metamorphic/GuildFlow](https://github.com/ursuswh-metamorphic/GuildFlow).

Testnet collaboration infrastructure: **Agreement → Task → Evidence → Acceptance → Settlement**.
Modern Guild full-stack testnet MVP: authentication, workspaces, guided agreements, evidence, independent escrow tranches and continuous reconciliation. Actual Aevum deployment and the first 2 tUSD8 settlement are verified. This is not a production financial service; no mainnet or real funds.

## Review first

- [Current status](docs/STATUS.md), [approved C01/D01 ADR](docs/architecture/adr/0001-agreement-candidates-and-previous-hash.md), [actual tests](docs/testing/RESULTS.md).
- [Registry walkthrough](docs/operations/REGISTRY_VERTICAL_SLICE.md), [Evidence and protected settlement](docs/operations/EVIDENCE_PROTECTED_SETTLEMENT.md), [Aevum deployment and wallet requirements](docs/operations/AEVUM_DEPLOYMENT.md).
- [Approved Modern Guild design](DESIGN.md), [final visual checkpoint](docs/design/production/FINAL_VISUAL_QA.md).
- [Actual Aevum results](docs/testing/AEVUM_LIVE_RESULTS.md): three contracts, 25 confirmed transactions, **2 = 1.6 paid + 0.4 refunded**, zero outstanding/escrow/allowance. [Final P0 acceptance checkpoint](docs/testing/FINAL_P0_ACCEPTANCE.md) explicitly records remaining gates.

Modern Guild is owner-approved and implemented. Earlier exploration concepts remain historical design evidence. Actual GitHub OAuth/source collection/Merkle proof/public anchor/project revocation and fresh webhook redelivery passed. Real MetaMask binding and EIP-712 signature are backend-verified; remaining extension transaction and operational acceptance are explicit in [the wallet report](docs/testing/WEBHOOK_METAMASK_HARDENING.md). P0 is not declared complete. The explicitly authorized Phase 4 advisory implementation and its remaining live-model gates are described above.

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
| Web | http://127.0.0.1:3000 — Modern Guild application |
| API | http://127.0.0.1:8000/docs — authentication, wallet, workspace, agreement and health routes |
| PostgreSQL | 127.0.0.1:15432 — local-only credentials in Compose/.env.example |
| Anvil | http://127.0.0.1:8545 — chain 31337, public disposable test accounts |
| Mailpit | http://127.0.0.1:18025 inbox; SMTP :11025 — synthetic local email |
| Private S3 (optional) | http://127.0.0.1:19000; console :19001 |

This Windows machine currently uses Mailpit http://localhost:28025 because Windows reserved the default port range. Set `GUILDFLOW_MAILPIT_HTTP_PORT=28025` in an ignored local environment file and pass it to the Mailpit-only Compose command; default CI/other environments remain 18025. SMTP stays 11025. See [local owner setup and receiver recovery](docs/operations/P0_BROWSER_OWNER_SETUP.md). Do not replace the running Aevum API/worker configuration with a port-only file.

API readiness requires DB, fresh worker heartbeat, expected RPC chain and fresh latest block. It does not prove email delivery or financial finality. Worker processes bounded durable GitHub deliveries and continuous historical/event reconciliation with canonical checks and reorg recovery. Ports are loopback-bound; Compose credentials are public local examples.

First run `docker compose build migrate api worker`, then compile contracts and run `node scripts/deploy-local-registry.mjs`. Generate an ignored local encryption key with `node scripts/configure-local-evidence.mjs`. Start the API with `docker compose --env-file .env.local-registry --env-file .env.local-evidence up -d --no-deps migrate api worker` while DB/Anvil/Mailpit are running. Avoid `up --build` afterward: it can recreate ephemeral Anvil. The deployer creates actual local AgreementRegistry, MOCK token, EvidenceRegistry and MilestoneEscrow. See the walkthroughs for real local signatures, funding, anchoring and protected settlement. No private key is accepted by the API.

Official MinIO Docker Hub/Quay images were inaccessible. Optional storage builds a pinned official source commit (see Dockerfile/NOTICE); build needs network. It is synthetic infrastructure smoke only. This slice stores bounded AES-GCM-encrypted snapshots in private PostgreSQL. Production retention/erasure, scanning, access audit, key rotation and storage selection remain open.

Stop without deleting data: `docker compose --profile storage down`. Anvil state is ephemeral. Do not run volume-removal commands unless you intend to discard local data.

## Verify and regenerate

Run from the NTFS development copy (or supported checkout):

```sh
npm run test:contracts
npm test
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
uv run --frozen python -m pytest -q
uv run --frozen python -m scripts.smoke_storage
```

Set `GUILDFLOW_TEST_DATABASE_URL` to the local database URL from .env.example to enable PostgreSQL integration tests; absent that variable they are explicitly skipped. Set `GUILDFLOW_RUN_CHAIN_E2E=1` with Anvil and Mailpit running for the actual SMTP/PostgreSQL/Anvil registry E2E. Tests migrate isolated random database schemas and remove only their own schemas. Python uses GUILDFLOW_ environment variables; `.env.example` is documentation, not automatically loaded. Private-S3 smoke uses its own random synthetic bucket, verifies an authenticated round trip and anonymous 403, then removes only that bucket.

Keep the shown order on a fresh clone: contract tests compile the artifacts consumed by the Node deployment-verifier tests. Running `npm test` first fails when `contracts/out` does not exist. `python -m pytest` also avoids relying on a generated pytest launcher that this Windows machine's application-control policy rejects; no host security policy change is needed. [Actual fresh-clone install/build/smoke evidence](docs/testing/FRESH_CLONE_RESULTS.md).

`npm run smoke:anvil` deploys a local MOCK ERC20 and checks 72/63/45 transfers using unlocked Anvil accounts. It refuses non-31337 chains. It is **not escrow or Aevum acceptance**. Run it on a fresh local chain, since its fixture expects initially zero recipient token balances.

`npm run smoke:aevum` is read-only. `npm run aevum:suite -- preflight` simulates constructors; prepare/record validates sequential deployment receipts and bindings. Existing actual deployments are under deployments/aevum; reuse them. The separate owner-authorized encrypted-keystore operator has already completed the bounded public-chain smoke. Never rerun it as a generic setup step. See the [demo runbook](docs/operations/DEMO_RUNBOOK.md), [hosted preparation](docs/operations/PRODUCTION_DEPLOYMENT.md) and [AI integration readiness](docs/architecture/AI_AGENT_INTEGRATION_READINESS.md).

Schema/fixture generation order: [shared artifact plan](docs/architecture/SHARED_ARTIFACTS.md). No hand-written duplicate API types; registry and test-only ABIs come from Solidity artifacts. The user-supplied repository is configured as `origin`; the review branch is `foundation/phase-0`. Publication and CI verification status are recorded in [STATUS.md](docs/STATUS.md). The owner authorizes pushing new code after each completed work turn, following the checks and reporting rules in AGENTS.md.

## Scope and limitations

Implemented: authentication/wallet/ACL, unanimous registry commitments, scoped evidence roots, immutable per-contributor escrow, claims/disputes/timeouts, amendment safety, GitHub collector/provenance, independent proofs, task/milestone/proposal/voting APIs, guided Modern Guild UI and persistent chain reconciliation. Actual local and Aevum payment evidence is recorded in [RESULTS.md](docs/testing/RESULTS.md). The existing read-only GitHub App has completed actual numeric-author source collection, independent proof, public anchoring, project disconnection and webhook retry/dedup. The project grant remains intentionally disconnected after that test; future imports need reauthorization. Real MetaMask bind/signature passed; extension transaction/recovery, hosted operations and full TC01–21 acceptance remain partial. No AI features, proof of work quality, legal enforceability or production security are claimed. See [security review](docs/security/P0_SECURITY_REVIEW.md), [specs](docs) and [AGENTS.md](AGENTS.md).

The existing GitHub repository was supplied by the owner. No registration, deployment, submission or source license has been created on the owner's behalf. Third-party notices: [NOTICE.md](NOTICE.md).
