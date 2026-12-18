# Final product acceptance · 18 December 2026

**Decision — controlled synthetic MVP review.** The core tests use synthetic identities, PostgreSQL and isolated Anvil with MOCK. No participant approval is inferred. The G1–G8 [release register](RELEASE_BLOCKERS.md) states which approvals and environments are still absent. [Screens and workflow guide](PRODUCT_POLISH_REPORT.md) and [lifecycle choices](OWNER_DECISIONS_REQUIRED.md) accompany this record.

## Scenarios

Results cover the indicated tests together. These are separate fixtures, not a recording of one browser session. Test modules are under backend/tests.

| Journey | Status | Direct observations and boundary |
|---|---|---|
| 1 · Lead creates project through final payout | PASS | test_workspace_api.py covers invitations and roles. test_payment_e2e.py uses signed v1, two milestones and three contributors. Six tasks reach SUBMITTED, which grants no financial acceptance. Six evidence proofs are checked before client acceptance. After the challenge interval six tranches settle. Contributors receive 120, 105 and 75 MOCK. Refund, outstanding and escrow balance are zero. Project archival remains undefined. |
| 2 · Change deadline or scope | PASS | In test_payment_e2e.py, freezing a one-hour extension for funded M1 returns 409. Client requests the extension for unfunded M2 in a v1 discussion. Lead links the proposal and two contributors vote YES. Active version stays 1 until all synthetic parties sign and activation confirms. v1 still matches its original manifest. M1 remains pinned to v1. Only the M2 deadline moves by 3600 seconds in its terms. A stale vote and duplicate M1 funding each return 409. The other branch revises prospective scope and allocations. Governance lifecycle, agreement and registry tests separately check stale and replayed actions. |
| 3 · Historical records | PASS | test_activity.py pins the TODO revision after a SUBMITTED edit. test_github_evidence.py resolves the original and superseding records across a task change. test_discussion_links.py verifies citation authorization. test_payment_e2e.py reads back both signed versions. Earlier overwritten edits cannot be reconstructed. |
| 4 · Activity and inbox | PASS | test_activity.py creates 32 issues plus another through the API and 105 messages plus a new write. It reads 100 then 6, and finds 106 distinct discussion keys using pages of 20. Wrong-filter cursor returns no rows. Tests cover scoped read acknowledgments, assignments and action visibility. The browser checks search, keyboard navigation to an original record, task history, individual and page read actions. The payment flow sees six TrancheSettled records. |
| 5 · Dispute | PASS | Separate Anvil branch of test_payment_e2e.py checks bounded resolution, isolated tranches, timeouts, duplicate claim rejection and canonical sync. Paid 257 plus refunded 43 equals 300 MOCK. Each milestone reconciles. GitHub import uses a synthetic HTTP fixture. |
| 6 · No provider | PASS | Human discussion, change proposals, governance and settlement need no model. test_browser_memory.py uses an existing synthetic suggestion to test captured citations and correction while analysis is disabled. A completion request is only discussion. No live inference or benchmark changes. |
| 7 · Recovery | PASS for isolated database, native restart and simulated failures. BLOCKED for local Compose | See drills below. test_reconciliation.py exercises RPC and fork failures. Browser escrow screenshot shows unavailable projection. End-to-end hosted recovery and actual monitoring remain untested. |
| 8 · Unauthorized operations | PASS | test_activity.py, test_discussion_links.py, test_workspace_api.py, test_agreement_api.py, test_settlement_api.py and contract tests cover project isolation, unavailable references, CSRF, role checks, signed metadata, stale requests and duplicate settlement. Two overlapping edits at the same revision produce one 200 and one 409. No new terminal lifecycle operation exists. |

## Checks and reproducibility

[CI 50232452408](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/50232452408) passed at 0e9b3c6d4c37bbdd733f8b9dc8e6b96985f50b95. Foundry 50 passed across seven suites, Node 69 passed, pytest 544 passed with one opt-in skip and one warning, design 37 passed, opt-in browser 1 passed with one warning. npm audit reported zero vulnerabilities. The following ledger records the subsequent implementation separately. Counts overlap and are never added.

[Final implementation CI 50234706286](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/50234706286) **PASS**. The checkout log confirms 5172fd51bad77f024a785d14b1ab97ade6ed95c0. The earlier [c222a0e run](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/50234093577) was cancelled when the retry fix superseded it. The final run includes that earlier change. Documentation recording this result follows the tested code commit.

| Linux runner step | Observed result |
|---|---|
| npm ci and uv sync --frozen | PASS |
| npm run test:contracts, npm test, npm run format:check | PASS 50 Forge across seven suites, 69 Node, formatting passed |
| npm run smoke:anvil, separate executor Anvil, uv run --frozen alembic upgrade head | PASS with PostgreSQL 17 and Mailpit service containers |
| uv run --frozen ruff check . and uv run --frozen ruff format --check . | PASS |
| uv run --frozen pytest -q | PASS 544, SKIPPED 1, one warning in 530.36 s. Verified test PostgreSQL container ID injection for the restore. Browser test runs separately below. |
| npm run check:generated, npm run typecheck, npm run build | PASS |
| npm audit --audit-level=moderate | PASS zero vulnerabilities reported by npm |
| npm run test:design | PASS 37 in 45.5 s |
| GF_BROWSER_MEMORY=1 uv run --frozen pytest -q tests/test_browser_memory.py | PASS 1 with one warning in 22.39 s against the built Next workspace |

Regression after the first CI run — submitting YES, YES, NO, NO originally produced four observations. The failing assertion in test_advisory_notifications_follow_authorized_actions reproduced the two extra entries. An exact retry now returns the existing proposal only after the lock, eligibility and freshness checks. Changing the choice still records a new event. python -m pytest -q tests/test_activity.py tests/test_work_items_api.py tests/test_governance_lifecycle.py -x passed 11 with one Starlette TestClient warning in 15.69 s on fresh PostgreSQL. This includes one-item inbox pages, a foreign cursor and all-or-nothing read receipt validation. ruff check . and ruff format --check . passed for 241 files. The first local output wrapper failed encoding the assertion marker on Windows. Rerunning with ASCII-safe output exposed the failing assertion before the fix.

### Encrypted restore on the Linux runner

The main pytest step receives the actual ephemeral PostgreSQL container ID. The all-accepted case calls tests/recovery_drill.py after settlement. It checks GitHub Actions, the localhost test URL and a random guildflow_test schema. Only that schema is dumped with pg_dump -Fc -n. The backup packs the evidence key and dump, encrypts with a random key, decrypts and checks byte equality. pg_restore --exit-on-error loads a new empty database in the disposable service. Neither the dump nor keys are uploaded.

PASS — 15 nonempty tables compare by SHA-256 of sorted JSON rows. They cover projects, guild members, project parties, agreements, signatures, linked messages, tasks, task revisions, evidence records, proposals, votes, vote observations, intents, chain events and inbox reads. Each restored snapshot decrypts with the recovered key and matches its Keccak content hash. Evidence retains task revisions. Active version is 2 and the restored activity view shows six settlements. This drill restores database records. It does not restore a chain, production secrets, a remote backup or an owner installation.

### Windows clean tree and local regressions

- PASS — exported 0e9b3c6 using git archive to fresh temporary NTFS storage. npm ci --ignore-scripts --prefer-offline --no-audit --no-fund installed 118 packages. Native npm run test:contracts passed 50, npm test passed 69, npm run typecheck and npm run build succeeded. Linux CI separately uses ordinary npm ci. Backend uv sync --frozen --offline installed 66 packages.
- BLOCKED — Windows policy error 4551 for the temporary pytest launcher. PASS via uv run --frozen --offline python -m pytest -q --disable-warnings --tb=short with 379 passed, 166 SKIPPED without integration services and one warning. Native Anvil in this checkout was also blocked by 4551. No OS policy changes.
- PASS — docker compose config -q. BLOCKED — docker info could not open dockerDesktopLinuxEngine. Full local Compose restart NOT_RUN. G: reported Full Repair Needed. No disk repair or owner database change.
- PASS — separate ephemeral PostgreSQL 17, Alembic through 0017, Uvicorn app.main:app and app.worker ran twice with a process and database restart between runs. The stored heartbeat survived and then advanced. GET /health/live and /health/ready returned 200 in both cycles. Stopping the loopback RPC fixture made readiness return 503 while database and worker remained healthy. The fixture supplied only eth_chainId and eth_getBlockByNumber. Actual chain integration is covered on Linux.
- PASS — isolated PostgreSQL python -m pytest -q tests/test_activity.py tests/test_discussion_links.py tests/test_workspace_api.py -x passed 18 with one warning. Separate tests/test_github_evidence.py::test_unmatched_claim_is_recorded_then_new_verified_record_supersedes passed. Earlier overlapping activity, discussion, GitHub, evidence adversarial and settlement module run passed 50. A task update initially failed when the ORM flushed before the revision change. Moving attribution before mutation and validating before status assignment resolved it.
- PASS — python -m scripts.export_schemas, npm run generate:types, npm run typecheck and npm run build. With the production Next build and GF_BROWSER_MEMORY=1, python -m pytest -q tests/test_browser_memory.py passed one test with one warning in 14.24 s. The first text search matched both a task and a message. The corrected assertion checks both and then filters to one discussion. Nine screens at 390, 768 and 1440 px showed no document overflow and no axe violations under the WCAG 2.0/2.1 A and AA tags. FastAPI TestClient bridges synthetic authenticated requests. No claim of manual screen-reader acceptance, TLS session coverage or exhaustive browser roles.
- NOT_RUN — live wallet signing, public deployment, OAuth renewal, external delivery, off-host recovery, AI research and owner-data migration. These remain separate from the isolated tests.
