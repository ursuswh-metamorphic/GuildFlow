# End-to-end verification · 18 December 2026

The [matrix](PRODUCT_COMPLETION_MATRIX.md) separates the original lead-created project model from the requested client-created variant. No owner identities, public broadcasts, external inference, hosted resources or live OAuth callbacks were needed. Observations on browser screenshots use synthetic records.

## Current verification

[Eight scenarios, CI, restart and encrypted restore](FINAL_PRODUCT_ACCEPTANCE.md) supersede earlier limits on discussion length, history, inbox and deadline testing. See [browser captures](PRODUCT_POLISH_REPORT.md) and [remaining gates](RELEASE_BLOCKERS.md).

## Earlier Linux CI

[Run 50222737307](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/50222737307) on d4045ac1d5d50ef97e91164741c4251908620da9 completed successfully. The preceding 95ab765 run was superseded. No public-chain receipt was produced or required for these isolated tests.

| Step | Actual result |
|---|---|
| npm run test:contracts, npm test and npm run format:check | PASS 50 Forge across seven suites, 69 Node and format |
| npm run smoke:anvil and uv run --frozen alembic upgrade head | PASS with local Anvil, PostgreSQL and Mailpit available |
| uv run --frozen ruff check . and uv run --frozen ruff format --check . | PASS |
| uv run --frozen pytest -q | PASS 540, SKIPPED 1, one warning in 501.29 seconds. The browser case is opt-in after the web build. |
| npm run check:generated, npm run typecheck and npm run build | PASS including OpenAPI, protocol types, ABI and golden vectors |
| npm audit --audit-level=moderate | PASS with zero vulnerabilities reported for that dependency snapshot |
| npm run test:design | PASS 37 in 41.1 seconds |
| GF_BROWSER_MEMORY=1 uv run --frozen pytest -q tests/test_browser_memory.py | PASS 1 with one warning in 3.68 seconds against built Next and Chromium |

The workflow enables both Anvil test flags. Both branches of the protected payment test therefore ran. It checks canonical successful receipts for each local send. The clean branch checks client proof readback and all six terminal balances. The dispute branch also checks independent Merkle verification and index reconciliation. This report records CI assertions, not a retained per-transaction journal for the ephemeral runner.

## Reproduction and scope

| Check | Result and environment |
|---|---|
| Baseline on 3e1a457 | Previous [CI](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/50099918270) succeeded. Local python -m pytest -q tests/test_scope_review.py tests/test_scope_replay.py --disable-warnings passed 25. |
| Python without services | PASS 379, SKIPPED 159, one Starlette deprecation warning in 27.57 s at the first linked discussion change. Command from backend was python -m pytest -q --disable-warnings --tb=short without database and local-chain variables. Repeat on d4045ac with identical flags passed 379, skipped 162 and reported one warning in 16.99 s. Service and opt-in browser checks are separate. |
| Real PostgreSQL 17 | All local database runs used a fresh disposable cluster on 127.0.0.1 with password authentication, no owner database and a per-test Alembic schema. A failed initdb stdin attempt created no test data. Subsequent runs used a one-use temporary password file and removed the disposable clusters. |
| First discussion run | FAIL 1, PASS 7 in test_discussion_links.py. Creating another team after activating the fixture registry hit its global active state. Creating both teams before activation fixed the setup without changing the guard. |
| PostgreSQL regression | FAIL 1, PASS 129 with python -m pytest -q --tb=short on test_discussion_links.py, test_intelligence.py, test_work_items_api.py, test_governance_lifecycle.py, test_workspace_api.py, test_reconciliation.py, test_settlement_api.py, test_github_evidence.py and test_transaction_replacement.py under tests/. Idempotent expiry was serialized as UTC on creation and +07 on readback. |
| Reruns | PASS 29 in 36.26 s for tests/test_settlement_api.py tests/test_discussion_links.py after UTC normalization including SET LOCAL TIME ZONE. PASS 9 in 6.62 s for tests/test_discussion_links.py tests/test_intelligence.py::test_ambiguous_conversation_retains_sources_and_requires_human_review after historical source retrieval. |
| Security and migration | PASS 37 in 16.71 s for tests/test_evidence_adversarial.py tests/test_auth_api.py tests/test_analysis_freshness.py tests/test_remaining_security.py tests/test_rpc_readiness.py with the same command. Includes an empty-schema downgrade through 0003 and upgrade to head. No count aggregation across overlapping runs. |
| Static checks | PASS ruff check . and ruff format --check . in backend, 237 files formatted. python -m scripts.export_schemas and npm run generate:types regenerated OpenAPI and API types. |
| Local build | BLOCKED on G: because npm ci failed with EISDIR on exFAT. The first NTFS copy missed the lockfile due to Git ownership detection. Explicit per-command safe.directory fixed copying. Plain Windows npm ci then failed on the pinned Foundry POSIX postinstall. npm ci --prefer-offline --ignore-scripts --no-audit --no-fund on the tracked NTFS source copy installed 118 packages. PASS npm run typecheck and npm run build on the updated code. |
| Local tests on NTFS | Initial npm test had 61 passes and 8 failures before contract compilation. npm run test:contracts passed 50 in seven suites including invariant tests, with Forge selector discovery warnings. Repeated npm test passed 69. npm run test:design passed 37 in 33.6 s against the design exploration. |
| Browser integration | PASS with built Next on 127.0.0.1 port 3197 and GF_BROWSER_MEMORY=1 python -m pytest -q tests/test_browser_memory.py. GF_TEST_NODE_ROOT pointed at the temporary JS checkout. Initial exact-label timeout and ambiguous decision selectors failed. Scoped selection of the form with the correction option passed in 3.28 s. A supplemental run on the updated build expanded the saved event, asserted its original quote and added 768 width, passing in 3.45 s. |
| External and hosted | NOT_RUN for fresh Aevum transactions, GitHub callbacks, Groq calls, real extension sends or production deployment. Local Docker Desktop BLOCKED because the daemon was unavailable. Prior [Aevum](testing/AEVUM_LIVE_RESULTS.md) and [GitHub](testing/GITHUB_LIVE_RESULTS.md) results remain dated evidence. |

The browser test drives real Chrome and a production Next build. Playwright routes API requests through a FIFO to a signed-in FastAPI TestClient with PostgreSQL. It forwards the browser CSRF header, supplies the test origin and permits only GET and discussion POST. It bypasses the Next proxy, browser cookie transport and real login. The registry and prior analysis use explicit doubles. The test checks the disabled analysis control, correction, completion request, unchanged analysis and horizontal overflow. The screenshots are [desktop](testing/memory-1440.png), [tablet with original](testing/memory-768.png) and [phone](testing/memory-390.png). They are separate fixture runs.

## Scenario evidence

| Scenario | Exercised behavior | Boundary |
|---|---|---|
| A | PASS for lead-created path. test_payment_e2e.py all-accepted exercises three contributors, two versions, six proof reads, six client acceptances and fixed payouts of 122, 103 and 75 MOCK combined across both milestones. | The contributor lead initiates and invites. Literal client creation is blocked by G1. |
| B | PASS. test_governance_lifecycle.py exercises rejected proposal, revision, actual synthetic signatures, application and stale vote rejection with a registry fixture. The payment integration links client discussion to a proposal, revises only unfunded M2 from 48/42/30 to 50/40/30, and checks M1 stays on v1. | Synthetic participants only. No owner vote, signature or consent. |
| C | PASS. test_payment_e2e.py dispute covers challenge isolation, rejected disputed claim, bounded resolver award, silent resolver fallback, client refund, duplicate rejection and index reconciliation. Verified conservation was 300 = 257 paid + 43 refunded. | Client disagreement takes the dispute route. No unilateral financial rejection button. |
| D | PASS for two contradictory participant messages, an explicit insufficient-information fixture, open question, exact quote, zero accepted obligations, no proposal and unchanged v0. Chrome records the correction while the provider is disabled. | Tests human review control flow. Semantic accuracy remains unmeasured. |
| E | PASS for provider changes, GitHub readback retries without invented evidence, manual upload, unavailable RPC and recovery from the persisted cursor. | Simulated failures, real persistence. |
| F | PASS for cross-project reads and links, role escalation, login replay, stale sequence, unauthorized signer, proposal replay, webhook validation, replacement scope, immutable history and double-claim rejection across PostgreSQL and Forge. | Automated negative cases have finite coverage. No external offensive testing. |
