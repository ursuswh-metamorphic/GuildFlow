# Backend/registry slice verification — 2026-11-29 ICT

Branch `foundation/phase-0`, starting at `7c506f1bfad0281226ec4f54e814dcb4f335865c`. Tests ran on implementation files before commit: registry/tooling `fe95797409b0335a01f6054dc3e8514cb3a2c8db`, complete backend/shared code `3a20e1af6a0bf7529d6a0e559702a64edebd908b`. Windows source is G:/GuildFlow (exFAT). Tests used the dedicated NTFS copy C:/Users/USER/AppData/Local/Temp/GuildFlow-phase0-20261129; formatted source, generated artifacts and public reports were copied back. Docker built from G:. Historical Phase 0 results: [PHASE_0_RESULTS.md](PHASE_0_RESULTS.md); those are not new executions.

Exact full backend invocation (PowerShell, from backend):

```powershell
$env:GUILDFLOW_TEST_DATABASE_URL='postgresql+psycopg://guildflow:local_only@127.0.0.1:15432/guildflow'
$env:GUILDFLOW_RUN_CHAIN_E2E='1'
uv run --frozen pytest -q
```

## Actual passing checks

| Command / directory | Actual result / scope |
|---|---|
| `npm ci --script-shell 'C:\Program Files\Git\bin\bash.exe'` / NTFS root | Clean frozen install succeeded; 118 packages added, 122 audited, 0 advisories. Foundry 1.7.1, compatible OZ Contracts 5.4.0. |
| `uv sync --frozen` / backend | Locked dependencies installed, including eth-account 0.14.0 and email-validator 2.4.0. Test Python 3.12.2; Docker Python 3.12.12. |
| `uv run --frozen ruff check .`; `uv run --frozen ruff format --check .` / backend | Passed; 55 files formatted after the runtime HTTP smoke addition. |
| `GUILDFLOW_TEST_DATABASE_URL=...; GUILDFLOW_RUN_CHAIN_E2E=1; uv run --frozen pytest -q` / backend | **104 passed, 1 warning, zero skipped/failed, 241.21s**. Output: backend-registry-tests.txt. Real PostgreSQL/migrations and SMTP/Anvil enabled. |
| `npm test` / root | **21 passed, zero skipped/failed**. Protocol/agreement vectors, native exit propagation, unsigned deployment and adversarial receipt verification. Deployment tests use labeled RPC fixtures, not public-chain receipts. |
| `npm run test:contracts` / root | **22 passed, zero skipped/failed**, 4 suites; 512 fuzz runs and 2 invariants, each 128 runs / 4,096 calls. Output: registry-contract-tests.txt. Solidity 0.8.30 / Paris. |
| `npm run format:check` / root | Passed after fixing empty-catch formatter instability. |
| Schema exporter; `npm run generate:types`, `generate:fixtures`, `generate:abi`, `check:generated` | API/protocol TS, shared agreement fixture and real Solidity ABI regenerated; final drift check passed. |
| `npm run typecheck`; `npm run build` / root | Passed shared/Next types and Next build. Web remains foundation notice, no production screens. |
| `npm audit --audit-level=moderate` / root | 0 advisories, also after clean reinstall. Point-in-time check, not a contract/security audit. |
| `npm run aevum:preflight` / root | Actual chain **44005**, official token code/6 decimals and full constructor simulation passed. PUSH0 worked, MCOPY unsupported. `transactions: []`; no signing/broadcast. aevum-registry-preflight.json. |
| `docker compose config --quiet` / G: | Passed; local Mailpit pinned and loopback only. |
| `docker compose --env-file .env.local-registry up -d --build migrate api worker` | Backend built/migrated; also reset ephemeral Anvil through dependency recreation (see below). |
| `uv run --frozen alembic current` / backend | Real local DB: **0003 (head)**. Component fixtures independently migrate/drop only owned random schemas. |
| Fresh `node scripts/deploy-local-registry.mjs`; `docker compose --env-file .env.local-registry up -d --no-deps migrate api worker` | Actual local registry/mock token/nonfinancial placeholder deployed; config refreshed without resetting Anvil. registry-local-deployment.json. |
| `uv run --frozen python -m scripts.smoke_registry_api` / backend | Actual Docker HTTP/SMTP/RPC: readiness, email login/cookie, EOA binding, guild/private project and logout/401 passed. No chain writes; registry-http-smoke.json. |
| `git -c safe.directory=G:/GuildFlow diff --check` | Passed; staged whitespace check repeated before commit. |

## Python coverage

| Component | Count | Scope |
|---|---:|---|
| Existing foundation tests | 25 | Health, strict integers, Unicode/raw-byte/Merkle vectors, DB/RPC freshness and CORS. No new live S3 smoke; storage code unchanged. |
| test_auth_api.py | 16 | PG token/session hashes, one-use/expiry/concurrent redemption, durable rate limits, origin/CSRF/logout, cookie flags, wallet session/domain/URI/chain/expiry, wrong signer/owner/code/replay, revocation and redaction. |
| test_workspace_api.py | 6 | Guild/admin roles, last admin, targeted invite expiry/replay, external client, private-project isolation including guild admin, distinct eligible bound parties, chain/membership and pagination. |
| test_manifest.py | 22 | Golden JCS/hash/root/proofs/digest/five signatures; integer/width/sort/duplicate/budget/payee/namespace/unknown-field/prevHash failures. |
| test_crypto_strictness.py | 6 | High-s, zero-r, zero-s, bad-v, short and nonhex signatures rejected. |
| test_agreement_api.py | 10 | Freeze/sign/calldata, wrong signer/domain/root, C01 expiry/new identity/history, freeze race, DB immutability, config/base version, revoked wallet, D01 v2/fixed parties, expired old deadlines with new work. Explicit RPC unit double. |
| test_chain_verification.py | 18 | Valid/pending/depth; wrong source/selector/project/version/root/hash/revert/removed log; reorg/state/code/chain/staleness/write-method rejection; malformed headers/receipt. Explicit RPC fixtures. |
| test_registry_e2e.py | 1 | Actual PG/SMTP/Anvil via ASGI, five signers, separate relayer, confirmed v1/v2, immutable v1, rejected replay/party edits. |

## Actual local chain evidence

Successful full E2E: registry `0x9a676e781a523b5d0c0e43731313a708cb607508`, **Anvil 31337**, nine SMTP deliveries, five parties. Original deployment: registry-e2e-deployment.json; activations: registry-e2e.json.

| Action | Actual tx hash | Block |
|---|---|---:|
| Registry deploy | `0x89189315bea722c0df85d29620b7b04cad94df42f95a413ddddc968e9ad906ce` | 2978 |
| v1 activation | `0x2d5fd1b29454e763e0ae44763b65d99c04199c48e27ababa3a3ce723a2e8c17d` | 3033 |
| v2 activation | `0x500a3c8c929d3352e96e2422a9fe7a334000f6450014fbe8982366dcb3d41289` | 3071 |

Receipts were canonical and matched events/state when tested. A later Compose rebuild reset ephemeral Anvil; these are historical observed local facts and cannot be queried on its replacement. Fresh current fixture deployment is separate. No local hash is Aevum explorer evidence. No funding/settlement is implied. ASGI E2E is not browser/hosted-network E2E; the additional HTTP smoke exercises rebuilt Docker directly. All users/emails/manifests are synthetic; keys lived only in test-process memory and no report exports secrets.

## Failures and corrections

| Check | Actual failure | Correction / limitation |
|---|---|---|
| OZ 5.6.1 / 5.5.0 EIP712 compile | Bytes uses MCOPY; invalid at Paris. Direct Aevum probe: -32000 invalid opcode MCOPY; PUSH0: 0x2a. | OZ 5.4.0 + Paris, then full registry creation eth_call passed. ADR 0003; no raised target or rewritten crypto. |
| Initial contract negatives | Selector-only expectation missed custom-error args; digest helper consumed expectRevert. | Full encoded errors; signatures computed before expectRevert. Final suites pass. |
| Pinned npm Foundry launcher | Did not propagate failed native exit code. | Resolve official pinned executable and forward exit; invalid-flag test proves failure status. |
| First Windows cast invocation | Native spawn UNKNOWN immediately after install. | Normal retry ran cast 1.7.1; no OS policy change. |
| Initial API/lint checks | Strict UUID body conversion, import/format and SQL/message line errors. | Explicit UUID adapter, lint/format fixes; final checks pass. |
| First final Python run | 7 failed / 93 passed: six cp1252 Unicode reads; nondeterministic ACL test replaced lead and correctly got 422, rather than intended outsider 404. | Explicit UTF-8 and select second contributor by ID. Corrected full run 104 passed includes four added malformed-RPC cases. |
| Overlapping log retry | Windows could not overwrite log held by first regression. | Waited and used a separate log; failed redirection is not counted as a test run/pass. |
| Staging lock copy | Source copy overwrote regenerated npm lock with old version. | Regenerate/copy correct lock; clean npm ci and affected Node/contracts checks passed. |
| Forge format check | Empty catch formatting unstable across runs. | Equivalent explicit returns in handler catch blocks; final format and all 22 tests passed. |
| Compose rebuild | Recreated dependency Anvil, deleting fixtures; getCode returned 0x. | Preserve historical receipts, redeploy fresh local fixtures; --no-deps restart. Guide builds before fixture deployment. Actual HTTP smoke passed afterward. |
| First HTTP smoke | Assertion expected wallet challenge 201; implemented/OpenAPI response 200. | Corrected test assertion; actual full HTTP smoke passed. |

Non-failing warnings: Starlette's httpx TestClient backend is deprecated in favor of httpx2. Minimal Foundry invariant harness omits optional target/exclusion metadata getters; explicit targetContracts and call tables confirm 4,096 handler calls/invariant, zero reverts. No independent security audit is implied.

## Not run / not accepted

- Actual Aevum deploy/faucet/activation/funding/anchor/claim/refund/dispute: **not run**. No dedicated public deployer/signing session or gas; tools only preflight, unsigned prepare and read-only verify. No public escrow exists. Constructor simulation is not deployment/finality.
- Hosted SMTP/TLS, public hosting, production sessions/retention, continuous indexer and automatic reorg recovery: not accepted by local tests.
- Complete TC01–21 / G1: open. Registry portions of TC02/09/13/17/19/20 exercised; escrow/evidence/dispute/conservation and live TC08 remain future work.
- Production UI remains unapproved/unimplemented. Existing design QA not rerun because UI files did not change; earlier results remain historical.
- GitHub-hosted CI outcome unverified. Workflow provisions PG/Mailpit/Anvil after compile; local results do not establish remote success. No merge, registration, license grant, submission or real-money action.
