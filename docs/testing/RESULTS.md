# Phase 0 verification results — 2026-11-29 ICT

Source/test state: new local repository, Phase 0 changes under review. Tests executed from the dedicated NTFS development copy at `C:/Users/USER/AppData/Local/Temp/GuildFlow-phase0-20261129`; generated files and reports copied back to G:/GuildFlow. This staging copy is not a separate branch or deployment. Docker Compose was built from G:/GuildFlow. Test timestamps in JSON are UTC (28 November UTC = 29 November ICT for these runs).

Tested implementation saved in commit **fdc1e108c8b3a4f6b797ac2342e3245c80646494** on `foundation/phase-0` (tests ran on those implementation files before commit). Baseline specs: f1108c7. Later GitHub publication was explicitly authorized by the user; see docs/STATUS.md. Remote CI results remain unverified; no application deployment exists.

## Actual successful checks

| Command / directory | Observed result / scope |
|---|---|
| `uv sync --frozen` / backend | Exact uv.lock environment installed (Python 3.12.2); final lock includes boto3 smoke tooling. |
| `pwsh -File scripts/prepare-windows-dev.ps1` / G:/GuildFlow | Complete NTFS source-copy/npm-ci/uv-sync setup succeeded; no project source deleted. Unused task-created G: virtual environment removed (empty directories needed a second native removal attempt). |
| `uv run --frozen ruff check .` / backend | Passed. |
| `uv run --frozen ruff format --check .` / backend | 18 files formatted/current. |
| `uv run --frozen alembic upgrade head` / backend | Applied 0001 to real Compose PostgreSQL on :15432; heartbeat-only schema. Offline `alembic upgrade head --sql` also generated expected DDL. No agreement migration implemented. |
| `GUILDFLOW_TEST_DATABASE_URL=...; uv run --frozen pytest -q` / backend | **25 passed, 1 warning, 0 skipped**. Real PostgreSQL freshness check; health fail-closed/CORS; wrong chain, stale/future block and RPC failure; strict amounts, Unicode JCS/keccak, odd/single Merkle vectors, altered bytes and exact ABI widths. Warning: Starlette deprecated httpx TestClient backend in favor of httpx2; no failed behavior observed. |
| `npm test` / root | **3 passed**: frozen JCS/raw bytes, OZ odd/single proofs/tamper and all terms-field binding vectors. |
| `npm run test:contracts` / root | **4 passed**, including **256 fuzz cases** for wrong-record inclusion rejection. Solidity 0.8.30 / Paris. No escrow/stateful conservation implementation/invariants are claimed. |
| `npm run format:check` / root | Passed forge formatting. |
| `npm run check:generated` / root | OpenAPI, protocol schemas/types, frozen hash vectors and test harness/mock ABI regenerated identically. |
| `npm run typecheck` / root | Passed root types and Next route type generation + tsc. |
| `npm run build` / root | Next 16.4.6 foundation notice built; only / and framework not-found route. Build does not prove application completion. |
| `npm run test:design` / root | **37 passed**. 45 screenshots at 1440/768/390; no overflow/runtime/axe violations in checked variants; keyboard dialog and disabled wallet execution. See docs/design/QA.md and design-tests.txt. |
| `npm audit --audit-level=moderate` / root | **0 vulnerabilities** after narrow uuid override. Audit is point-in-time package advisory evidence, not a source/contract security audit. |
| `docker compose config --quiet` / G:/GuildFlow | Passed. Base images and PostgreSQL pinned by exact manifest digest. |
| `docker compose up -d --build api worker anvil web` | Built and started local DB/migration/API/heartbeat worker/Anvil/web. See compose-smoke.json for actual HTTP/readiness checks. |
| `node scripts/smoke-compose.mjs` | /health/live 200, /health/ready 200 (DB/worker/RPC), web 200 with foundation notice. Foundation readiness is not payment readiness. |
| `docker compose --profile storage up -d --build objects` | Official-source MinIO build succeeded, service running at :19000/:19001; /minio/health/live returned 200. |
| `uv run --frozen python -m scripts.smoke_storage` / backend | Private authenticated synthetic-file round trip passed; anonymous GET 403; its random bucket/object removed. See storage-smoke.json. No customer bytes/retention/encryption claim. |
| `npm run smoke:anvil` / root | Actual local chain-31337 mock ERC20 deployment and 3 transfers; exact balances 72/63/45 × 10^6. Confirmed local hashes/addresses in anvil-smoke.json. No escrow/payment acceptance. Local chain is ephemeral. |
| `npm run smoke:aevum` / root | Actual read-only chain 44005, nonempty official tUSD8 code (1,496 bytes), decimals 6, block/hash/code hash in aevum-readonly.json. **No Aevum transactions**, transactions array empty. |

## Failures encountered and resolution

| Check | Actual failure | Resolution / remaining limitation |
|---|---|---|
| Initial sandbox shell reads | G:/GuildFlow access denied; shell fell back to runtime directory, so initial git command said not a repo. | Scoped elevated repository reads verified directory contained only docs/AGENTS. Git initialized locally after reading all specs. |
| Initial npm dependency resolution | TypeScript 7.0.2 conflicts with openapi-typescript 7.13.0 peer ^5.x. | Pinned verified TypeScript 5.9.3, no --force/legacy-peer-deps. |
| npm installation on G: | ENOSPC extraction errors and EISDIR on workspace symlink. | Inspected volume: KINGSTON / exFAT, ~12 GB free then. NTFS staging installation succeeded. Do not claim native exFAT npm support. |
| Initial SQLAlchemy schema export | Windows application control transiently blocked loading a newly copied native extension. | Ordinary retry succeeded; no application-control policy changed. Final tests ran normally on NTFS. |
| Foundry npm postinstall under cmd | `TARGET_TOOL=anvil` not recognized (POSIX environment assignment). | Used installed Git Bash as npm script shell; exact Foundry 1.7.1 packages ran. |
| First dependency audit | Four moderate entries via OZ/MetaMask dependency chain to uuid <11.1.1. | Verified narrow override @metamask/utils → uuid 11.1.1; hash/tests still pass; final audit zero. |
| MinIO image pulls | Docker Hub repository unavailable; official Quay returned 401. | Pinned official source commit build. No unknown mirror, paid product or public bucket substituted. |
| Compose initial DB/storage start | Windows refused reserved/inaccessible host ports 5432 and 9000. | Loopback 15432 / 19000 / 19001 succeeded; no existing service stopped. |
| Ruff initial checks | Test formatting/line length issues. | Ruff format/fix; final lint and format pass. |
| Staged whitespace check | CLI inventory header contained trailing table padding. | Trimmed only trailing whitespace; final staged whitespace check clean. Schema exporter explicitly writes LF for cross-platform generated-artifact consistency. |
| Starter PDF extraction | Default console encoding could not print Unicode bullet. | Bundled Python -X utf8 read all 8 pages; no evidence fabricated. |
| Git status on exFAT | Git flagged dubious ownership because the filesystem cannot record ownership. | Use per-command `git -c safe.directory=G:/GuildFlow ...` for this explicitly selected repository; no global exception added. |
| Design visual inspection | Small mobile details; state headers implied a funded agreement when data unavailable. | Corrected font sizes/state labels, regenerated and verified screenshots. |

## Not run / not accepted

- GitHub-hosted CI: workflow created; remote run outcome **not observed**. The branch was subsequently pushed at the user's request (docs/STATUS.md); this is not evidence of a CI pass.
- Actual Aevum deploy, token approval/funding/anchor/submission/accept/claim/refund/dispute: not run. No signer/test-wallet session or faucet funds supplied. Compiler/EVM target remains provisional for Aevum.
- TC01–21 application acceptance: **open**. No production financial code, source ingestion, auth/ACL, indexer or live wallet UI exists. Do not convert foundation test counts to P0 acceptance.
- Design selection and root DESIGN.md approval pending; no production interface was implemented.
- Uniqueness conflict C01 and prevHash clarification D01 remain prerequisites for agreement implementation. Track-fit/registration and demo-wallet/faucet verification remain external dependencies.
