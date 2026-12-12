# Final P0 hardening checkpoint — 2026-11-29

## Product continuation — 12 December 2026

Final implementation `50a849e5224bf4c5f0e988da51457c6523e6d40b`: [CI 48944320998](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/48944320998) **all gates success**; **372 Python passed, zero skipped**, one existing warning, 307.75s; **69 Node / 50 Solidity / 37 design** (39.4s). [Numeric summaries](product-ci-test-counts.json), [exact step metadata](final-product-completion-ci.json). Commands: workflow frozen `pytest -q`, `npm run test:contracts`, `npm test`, generated/type/build/audit checks and `npm run test:design`. Latest local full run: **366 passed, 1 skipped**, warning 1, 559.59s; the consumed owner-side executor acceptance was intentionally not repeated. Final separate `python -m pytest tests/test_executor.py tests/test_executor_fixture.py -q`: **49 passed**, warning 1, 2.44s. Targeted counts overlap and are not added. Local and CI differ because CI uses its own disposable chain/fixture and includes the final receipt/identity tests.

Actual owner-approved unfunded proposal is **OPEN with zero votes**; no new signature/activation/funding/public transaction. Fifteen current authenticated responsive screenshots pass their executed axe/page-error/overflow checks. Independent checkout/build source is `50a849e`, not a fresh end-to-end AI rerun. Old executor TEMP journal retention/failed archive remains a known gap; the old grant is retired. [Complete report and remaining gates](../PRODUCT_COMPLETION_REPORT.md). Earlier intermediate results below retain their original scope.

Actual full-project Groq prompt-14 workflow/app PASS, four HTTP200 calls, 11,493/1,363 reported tokens; [trace](../ai/runs/product-project.json). Nine authenticated actual responsive screenshots, zero axe/page-error/overflow, no intercepts/model/wallet/financial writes; [report](product-browser.json). Complete preference-memory suite **306 passed**, warning 1, 546.44s. **69 Node / 50 Solidity / 37 design** passed separately; generated API/ABI/fixtures, TS, Next production build, Ruff and npm audit zero passed. Later executor-inclusive final run is recorded when complete, not inferred.

Isolated executor **44 deterministic tests + one actual separate-chain acceptance** passed; one original claim, no replacement/public broadcast, fixed .8 MOCK payout/1.2 outstanding, fee below cap. [Exact details and failed attempts](AGENTIC_SETTLEMENT_RESULTS.md). No existing wallet/key/financial state was replaced. Additional source-deletion/alignment/proposal target: **15 passed**, warning 1, 5.49s. Credential/alignment/proposal target with no DB env: **25 passed, 1 skipped**, warning 1, 0.11s; these overlapping targets are not summed into full counts. An initial target command used a nonexistent test filename and ran zero tests; corrected filename passed.

Actual synthetic comparison: 12 calls, 11 validated runs/one strict alignment rejection; no benchmark F1 claim. Actual Option 1 preparation: one call, 3,817/892 tokens, no governance write, selected output [here](../ai/runs/option-one-preparation.json). Its semantic issues were curated for owner review, not passed through as new acceptance authority. [Measured evaluation and limitations](../ai/EVALUATION_RESULTS.md).

## Final release checkpoint — 10 December 2026 ICT

**270 Python / 69 Node / 50 Solidity / 37 design tests passed**; targeted subsets are included, not added. Generated clients, typecheck, production builds, Solidity formatting and Ruff passed (137 Python files formatted in the latest check). npm and 52 pinned production Python packages had zero known advisories. [Commands, logs, exact CI and failures](FINAL_RELEASE_VERIFICATION.md).

Exact application/release **95aa54ce3996b81b7754b3a452ae174341907e25** passed [Actions 48375134107](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/48375134107), all workflow gates success; [metadata](final-release-ci.json). Later audit/report-only checks: seven CJS syntax checks, 20 release documents/267 local targets, Ruff and corrected diff whitespace checks pass. No additional full-suite/model-quality count is inferred.

The independent fresh-clone Docker package ran a complete actual local synthetic payment/evidence/dispute flow, then retained the same state across restart with three snapshot hashes/proof paths checked. **30 authenticated local responsive screens and nine actual Aevum read-only screens passed**, zero axe/page errors/overflow, no rendering interception, wallet requests or model calls. Public readback confirmed **26 existing canonical receipts** and **2 tUSD8 = 1.6 paid + 0.4 refunded**, zero outstanding/held/allowance. Original eight financial/evidence table digests remain unchanged. [Final report](../FINAL_RELEASE_REPORT.md).

Actual model continuation: nine requests, corrected synthetic extraction/grounding/timing pass, one semantically inadmissible composition option rejected, newest full project job HTTP 413. Four more Free requests approved but unused; daily job window opens after **10 December 21:51:41.533 ICT**. No quota bypass or full AI/human-proposal acceptance. Overall P0/release remains **PARTIAL / submission NO-GO** for the explicitly listed owner and real-integration gates. Historical results below retain their original scope.

## Actual Groq Free Plan continuation — 9 December 2026

**11 actual requests** (7 project/4 synthetic), all within explicit owner allowance; paid budget US$0, no plan upgrade. Three full project attempts FAILED (source span, context size, provider HTTP 413). Synthetic B2 also FAILED despite correct out-of-scope extraction; grounding confused scope with entailment and when returned invalid source IDs. Final source-only one-request project diagnostic returned SUPPORTED for a verbatim operator candidate, not an end-to-end AI success. [Actual results and raw synthetic outputs](GROQ_LIVE_RESULTS.md), [computed request/usage totals](phase4-groq-budget.json).

Final complete local suite **261 passed**, one warning, 391.73s: [output](phase4-full-python.txt). Targeted **37 passed** (included; one warning, 24.09s), Node **69 passed**; generated/typecheck/Ruff (126 files) and final Docker API/worker builds passed. First full run 257 passed/1 historical Anvil RPC failure; subsequent Windows run hit native stack overflow. An isolated loopback-only Anvil preserved original state; its intermediate 259-pass checkpoint is retained separately. Final v6/disabled-provider/readiness [runtime check](phase4-groq-runtime.json) passed. Exact implementation `1143bfc411acd4fbe0c406486ce88df478d304cc`: [CI 48337183924](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/48337183924) **completed/success**, every gate passed, [metadata](phase4-groq-ci.json). These counts overlap and are not added together; later report-only commits do not imply another full run.

## Phase 4 advisory intelligence — 9 December 2026

Final full Python suite: **253 passed**, one warning, 380.90s, actual PostgreSQL/SMTP/Anvil integration; [log](phase4-full-python.txt). Targeted intelligence/proof suite: **29 passed**, 22.28s, explicitly injected provider/registry doubles; [log](phase4-python.txt). These counts overlap. Ruff check/format, generated types, typecheck and native/Docker production builds passed. Locked Node: **69 passed**; Foundry: **50 passed**, 0 failed/skipped; existing design suite: **37 passed**. Additive migration history preservation is [verified by counts and content digests](phase4-history.json).

Six final browser checks passed at 1440/768/390: zero axe violations, page errors or overflow, [machine-readable report](phase4-browser.json). Actual login/discussion/context services are separate from labelled AI render-only fixtures. No actual LLM run or new Aevum transaction is claimed. Groq is selected and the owner approved case labels; credential entry and quota/spend confirmation still block actual model evaluation and subsequent human negotiation. [Complete commands, evidence and limitations](PHASE_4_RESULTS.md). Retained failed attempts: [source-tree Node dependencies](phase4-full-first-failure.txt), [staged deployment fixtures](phase4-full-stage-failure.txt), [earlier browser harness page state](phase4-browser-failure.txt). Corrected reruns passed. [Research source analysis](../ai/UPSTREAM_RESEARCH_ANALYSIS.md).

Final production implementation `d993e5a1b95ab6902b1c8575a663f5af1ba0afbf`: [CI 48298590031](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/48298590031) **completed/success**, every gate passed; [exact metadata](phase4-ui-ci.json). Non-spending authorized context-size preflight also passed, [metadata](phase4-context-preflight.json). This follow-up adds reporting/preflight tooling only; no additional full-suite or model-quality count is inferred from it.

Final replacement CI: implementation **1852a57c579a13e3f6e391304b54f588a1d3a486**, [run 46871125895](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/46871125895), **completed/success**, every workflow gate passed. [Metadata](replacement-ci.json). Local exact counts remain 224 Python/69 Node/50 Solidity; no count is inferred or added from remote metadata. Later CI-record changes affect documentation/evidence only. Whole P0 remains PARTIAL for explicitly remaining live/manual/operational gates.

2026-12-02 replacement continuation: **224 Python passed**, one warning/no skips/459.61s; **69 Node**, **50 Solidity** passed. Targeted 43 are included in 224, not added. Generated/type/format/Ruff, production Docker build, additive migration/count preservation and live OpenAPI identity checks passed. Browser replacement fixtures passed pending→confirmed/history/error at 1440/768/390, zero axe/page errors/overflow and zero wallet calls. Owner reconnect is manual owner-reported PASS. Actual post-rollout GitHub retry/DB dedup PASS. [Complete scope, failures, commands and evidence](TRANSACTION_REPLACEMENT_RESULTS.md). No actual MetaMask replacement, new public-chain transaction or whole-P0 completion claimed. Remote CI for this code must be observed separately.

Final QA revision cd3d4533f951f525bf830a0fedc46092dd52d4ca [CI 46861630786](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/46861630786) completed/success on all workflow gates. Subsequent manual reconnect attempt reported rejection twice; [exact owner messages](metamask-reconnect-20261202.json), no successful reconnect inferred. Replacement recovery is an implementation/acceptance gap, not a passing fixture test: current intent hash binding rejects a different transaction and the recovery form prefers the stored hash. [Current limits](WEBHOOK_METAMASK_HARDENING.md). This follow-up changes documentation/evidence only; diff/format checks passed.

2026-12-02 release verification: implementation b55cb9a534547c9317c6269308e8c1b63758942d [CI 46859786468](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/46859786468) completed/success, including complete real local-service integration, build/generated/type/audit and design gates; [actual metadata](webhook-wallet-ci.json), no exact counts inferred from metadata. Fresh remote NTFS clone passed frozen npm/uv installation, **50 Solidity**, **69 Node**, **9 targeted Python** tests, generated checks and production build; [commands, initial failures and scope](FRESH_CLONE_RESULTS.md). Four wallet-provider cases and three 1440/768/390 dialog views passed, zero axe/page errors/overflow. Later report/harness commit CI is a separate run.

2026-12-02 latest webhook/wallet continuation: actual fresh retry 3857323671701946368 and receiver dedup PASS, read-only before/after durable counts unchanged; Node 69 passed, 9 new Python tests passed (one warning), typecheck/Ruff passed; patched ws audit reports zero known vulnerabilities. Real MetaMask Cancel screenshot PASS; initial Confirm FAILED, then digest-preserving explicit-domain fix and real retry PASS with one backend-verified signature, no activation/funding. Account switch and wrong-network are manual owner-reported PASS. Four controlled browser cases PASS separately. Docker/webhook restored; web/API/Mailpit/webhook all 200 and readiness checks true. [Exact scope, commands, logs, failure history and limits](WEBHOOK_METAMASK_HARDENING.md). Do not add targeted counts to the prior full suite or treat provider fixtures as MetaMask transaction acceptance. Updated-commit CI remains a separate check.

Latest post-anchor run completed: **193 Python passed**, one Starlette warning, no skips, 417s; **66 Node passed**, **50 Solidity passed**; generated/type/format checks passed. [Full current evidence](POST_ANCHOR_RESULTS.md) supersedes earlier pending-run notes. Public anchor verification, conservation, project revocation and responsive proof UI PASS; remaining live/manual/hosted limitations are explicit.

2026-12-02 post-anchor checkpoint: [actual public tx](https://explorer-test.qday.info/tx/0x910c8064af0763442c5cf681baefdadd4eb4bd0b6c00d415e4cf990ec822e969), independent receipt/block/code/calldata/event/state/proof verification PASS; batch confirmed. Project-grant disconnection/import-409/preserved-proof checks PASS. Fresh conservation PASS: 5 tUSD8 total; settlement 2 = 1.6 paid + 0.4 refunded; escrow/allowance/outstanding zero; cumulative fee 0.007086883 tQDAY. Actual read-only evidence verification UI passed three responsive screenshots with zero axe/page errors/overflow. Wrong-network case is manual owner-reported PASS, no independent UI capture. [Evidence and scope](GITHUB_LIVE_RESULTS.md). Fresh Node 66 and Solidity 50 passed; generated/type/format passed. Complete Python rerun pending; no counts inferred from partial output. First Python launch was not executed because automatic approval review timed out; its permitted retry started successfully.

2026-12-02 real browser binding: active wallet row and consumed challenge verified after owner MetaMask signing; verified_at 07:53:49.601223 UTC, chain 44005. [Binding evidence](browser-wallet-binding-20261202.json). Do not equate this with complete TC19 or a verified rejection message. Scoped anchor console issue: no password prompt reported, no anchor Python process or transaction journal observed. Noninteractive child isolation added; real validate_vault() returned successfully without unlocking. Latest `pytest -q tests/test_github_anchor_operator.py tests/test_aevum_operator.py`: 27 passed, one existing warning, including three new validator-isolation/fail-closed regressions. Ruff check/format passed after fixing UP022. [Exact log](github-anchor-tests-console-20261202.txt). No new public receipt claimed.

2026-12-02 actual GitHub collector PASS: exact owner repository grant, numeric OAuth/PR author mapping, SOURCE_VERIFIED ingestion, private snapshot/canonical hashes, identical import dedup and independent Merkle proof all executed. [Actual evidence and limitations](GITHUB_LIVE_RESULTS.md). Scoped unsigned Aevum anchor simulation passed; no broadcast. `pytest -q tests/test_github_anchor_operator.py tests/test_aevum_operator.py`: 24 passed, one warning (9 new tests, 15 reused), [log](github-anchor-tests-20261202.txt). Ruff format/check passed. Acceptance-driver ESM interop failure corrected; repeated actual import passed. MetaMask binding/rejection and actual on-chain GitHub root remain pending; previous full-suite counts are not rerun or incremented here.

2026-12-02 webhook restoration: checksum-verified existing cloudflared binary and existing gateway restarted. New public origin passed root=200, /docs=404, /api/v1/me=404, invalid-HMAC=401 ([report](webhook-restored-20261202.json)). Existing App hook update and synthetic redelivery request returned success/202. GET delivery metadata still showed the historical November 29 receiver/receipt; new delivery is NOT verified ([metadata](webhook-redelivery-20261202.json)). DB counts: one UNMATCHED webhook, 14 RECORDED evidence, zero active repository grants. No source verification or public-chain anchor claimed.

2026-12-02 restored-session preflight: owner-authorized Excalidraw stop succeeded only after local export of all 158 canvas elements outside Git. Existing corrected web container started; GET localhost:3000 returned GuildFlow's actual title; GET /health/ready returned ready with all three checks true. Public wallet readback at canonical Aevum block 4662292: 0 native/0 token units, no account code, no transactions. Python RPC attempt failed HTTP 403; Node fetch succeeded. Existing GitHub App authentication, selected repository and actual PR #1 readback passed using `python -m scripts.verify_github_app --check-deliveries`; those delivery statuses are historical, while the old tunnel is currently unreachable. Repository grant count remains zero; live collection and real MetaMask consent/signing are pending. The unsigned draft/task prepare command reran idempotently and retained the same IDs. No complete suite rerun or new financial acceptance is claimed for this operational-only checkpoint.

2026-12-02 continuation: repository OAuth redirect defect fixed. `npm run typecheck` passed; `docker compose build web` passed. `GUILDFLOW_BUILD=<locked NTFS copy> node docs/testing/github-oauth-redirect.cjs` passed two production-image browser fixture scenarios (redirect success, 403 no navigation), zero page errors; [machine-readable report](github-oauth-redirect-results.json). Initial incomplete fixture DTOs caused failed attempts before correction; no live consent was performed by this test. `node --check docs/testing/live-github-acceptance.cjs` and `... prepare` passed, using actual local API and a fresh unsigned draft/task. `... collect` intentionally stopped at the absent owner repository grant (zero active grants); it is not a collection PASS. API readiness returned 200; migration is 0007. No new public transactions. [Owner setup and current port conflict](../operations/P0_BROWSER_OWNER_SETUP.md).

Current results: 181 Python passed with real local PostgreSQL/SMTP/Anvil, 66 Node passed, 50 Solidity passed. Generated artifact check, typecheck, production build, Solidity formatting and Ruff passed. New bounded proxy-body tests and actual local HTTP 413 verify the security fix. Final browser check: 24 screenshots with zero axe/page errors/overflow; separate actual Aevum role check: six views, zero transaction. Isolated DB restore and dependency/history scans are documented with their limits. [Exact commands, TC01–TC21 outcomes and evidence](FINAL_P0_ACCEPTANCE.md), [security review](../security/P0_SECURITY_REVIEW.md). Overall P0 is PARTIAL; real OAuth/source collection and browser-wallet gates remain. Do not add historical counts below to this run.

# Actual Aevum integration — PASS

[Live run evidence](AEVUM_LIVE_RESULTS.md): faucet receipts verified; full local owner-operator rehearsal passed; 15 adversarial operator tests passed. 25 actual public transactions passed: three verified contracts, agreement/evidence/funding, partial dispute and 2 = 1.6 paid + 0.4 refunded; empty escrow and zero residual allowance. Independent public readback and six browser/accessibility screenshots passed. Actual fees 0.007007585 tQDAY. No local receipt is labeled public.

# Latest checkpoint: Phase 3

[Phase 3 actual results and limitations](PHASE_3_RESULTS.md) supersede the older checkpoint below: 166 full-suite Python tests, 63 Node tests and 50 Solidity tests passed; actual local payment/browser flows and 24 authenticated accessibility screenshots passed. Public Aevum deployment/payment are now verified above; live contributor OAuth-to-evidence acceptance remains incomplete. Read the linked report for final guard regression checks and exact evidence boundaries.

# Modern Guild frontend follow-up — 29 November 2026

The owner-approved application and actual local integration are recorded in [FRONTEND_RESULTS.md](FRONTEND_RESULTS.md). The current run includes production web builds, responsive browser checks, real session/wallet binding, actual Anvil settlement conservation and 21 PostgreSQL-backed settlement API regressions. Counts below describe the earlier protected-settlement implementation run.

# Evidence / Protected Settlement verification — 2026-11-29 ICT

Branch `foundation/phase-0`; starting revision `8a99c169a70e4446922a691f184a1a64f0070b33`. Tests ran on the final implementation before commit. Windows source `G:/GuildFlow` is exFAT; dependencies/builds used `C:/Users/USER/AppData/Local/Temp/GuildFlow-phase0-20261129` on NTFS. SHA-256 comparison confirmed every Python/Solidity/script source matched the tested staging copy before publication. Docker built the same source. Historical runs are preserved in [REGISTRY_RESULTS_20261129.md](REGISTRY_RESULTS_20261129.md) and [PHASE_0_RESULTS.md](PHASE_0_RESULTS.md); their counts are not added to these results.

Published implementation/report commit: `5bf78ae2c423fb09314dd717cad797adb6616dd1`. Authorized `git push origin foundation/phase-0` succeeded and remote ref matched local HEAD; working tree was clean. Staged whitespace check initially caught one extra blank line in the saved build log; trimming that log ending resolved it without source changes. This publication-only follow-up does not rerun application tests. GitHub CLI unavailable; remote CI remains unverified.

## Final actual checks

| Command / directory | Actual result |
|---|---|
| `uv sync --frozen`; `uv pip check` / backend | Exact lock installed; 66 installed packages compatible. New pins PyJWT 2.15.1, cryptography 50.0.2 and python-multipart 0.0.34. Python 3.12.2 locally, Docker 3.12.12. |
| `uv run --frozen ruff check .`; `uv run --frozen ruff format --check .` / backend | Passed; 86 files formatted. |
| `GUILDFLOW_TEST_DATABASE_URL=...; GUILDFLOW_RUN_CHAIN_E2E=1; uv run --frozen pytest -q` / backend | **151 passed, 1 warning, 0 failed/skipped, 376.18s**. Real PG/migrations, SMTP and Anvil enabled. [Output](protected-settlement-pytest.txt). Prior complete run 150 passed before the final state-mismatch adversarial case; final run supersedes it. |
| `npm run test:contracts` / root | **50 passed, 0 failed/skipped, 7 suites**. Five fuzz tests × 256 = 1,280 cases; four invariants × 128 runs × depth 32 = 16,384 handler calls, final zero handler reverts. Solidity 0.8.30 / Paris / OZ 5.4.0. [Output](protected-settlement-contracts.txt). |
| `npm test` / root | **49 passed, 0 failed/skipped**. Shared vectors, independent evidence verification, scoped deployment preparation and adversarial receipt/dependency verification. Deployment tests use explicit RPC fixtures, not public receipts. [Output](protected-settlement-node.txt). |
| `npm run format:check` / root | Passed final contract formatting. |
| `uv run --frozen python -m scripts.export_schemas` / backend; `npm run generate:types`, `generate:abi`, `generate:fixtures`, `check:generated` / root | OpenAPI/error DTOs, generated TS, real three-contract ABIs and shared commitment vectors regenerated together; drift check passed. |
| `npm run typecheck`; `npm run build` / root | Passed shared/Next types and foundation build. Initial native build-worker crash corrected by unchanged isolated retry; [successful output](protected-settlement-build.txt). No production screens implemented. |
| `npm audit --audit-level=moderate` / root | 0 advisories. No independent contract audit implied. |
| `npm run test:design` / root | **37 passed, 44.5s**. Existing concept exploration responsiveness/keyboard/axe/states, no approved production UI. [Output](protected-settlement-design.txt). |
| `npm run aevum:suite -- preflight` / root | Actual chain 44005 / official tUSD8 six decimals; all three constructors PASS via eth_call. [Report](aevum-suite-preflight.json). Empty transactions array; state overrides are simulations, not deployed dependencies. |
| `docker compose ... config --quiet`; `docker compose build migrate api worker` / G: | Passed. Rebuilt backend images, then restarted only migrate/api/worker with --no-deps; existing Anvil preserved. |
| `docker compose wait migrate`; `uv run --frozen alembic current` / backend | Migrator exit 0; real public DB **0005 (head)**. Isolated-schema upgrade/downgrade/upgrade round trip also passed in pytest. |
| `uv run --frozen python -m scripts.smoke_registry_api` / backend | Actual rebuilt Docker HTTP/SMTP/RPC passed readiness, one-use email login/cookie, EOA wallet binding, private workspace/project and logout revocation. [Report](protected-settlement-http-smoke.json). No chain writes. |
| `uv run --frozen python -m scripts.smoke_storage` / backend | Actual optional MinIO authenticated synthetic round-trip, anonymous 403, digest and owned-bucket cleanup passed. [Report](protected-settlement-storage-smoke.json). Collector storage is encrypted PostgreSQL, not this S3 smoke. |
| `node scripts/verify-evidence.mjs --file docs/testing/payment-proof-anvil.json --rpc http://127.0.0.1:8545 --chain-id 31337 --registry ... --registry-code-hash ...` / NTFS root | Real canonical local inclusion/anchor PASS again after backend restart; no chain reset. Authorship/quality false, GitHub not reauthenticated. Actual registry/hash in the proof report. |

PowerShell backend invocation:

```powershell
$env:GUILDFLOW_TEST_DATABASE_URL='postgresql+psycopg://guildflow:local_only@127.0.0.1:15432/guildflow'
$env:GUILDFLOW_RUN_CHAIN_E2E='1'
uv run --frozen pytest -q
```

Tests migrate/drop only owned `guildflow_test_<uuid>` schemas. No synthetic private keys are exported to reports/API. Local signing keys exist in test-process memory; public deterministic golden-vector keys are never Aevum wallets.

## Component coverage

| Component | Final checks |
|---|---|
| Existing auth/workspace/protocol/registry | 104 Python checks, including real five-party SMTP/Anvil registry version/replay flow. Relevant fixtures/config now use the actual local contract suite. |
| Work items / proposals | 6 Python: author/read/revision ACL, fixed contributor ownership, signed criteria, advisory majority, exact proposal binding/activation and funded/unfunded amendment races. |
| GitHub / evidence | 9 Python: OAuth state/PKCE/granted repo/numeric identity, HMAC/replay, durable worker retry/readback, source revision/supersession, private encryption/immutability, upload idempotency/quota/content, scoped batches and ACL/export. Explicit HTTP fixture only. |
| Settlement APIs | 20 Python: unsigned intent actor/idempotency rules, immutable payload, unknown/pending/reverted/reorged states, exact transaction/event checks, removed/wrong-scope/root/state mismatches and ownership. Explicit RPC fixtures. |
| Funded adapter | 4 Python: verified code/dependencies/block pinning, unconfirmed funding and RPC/config failures fail closed. |
| Evidence adversarial / migration | 7 Python: malformed/oversized/wrong-identity PR readback and isolated migration round trip. |
| Payment integration | 1 Python: real PostgreSQL/SMTP/Anvil, five parties/separate relayer, two signed versions/two funded milestones, six source-fixture records/roots, all financial transitions, independent JS chain verifier and terminal conservation. |
| EvidenceRegistry | 5 Foundry: scoped membership/caller, idempotent facts, disabled operator/config, fuzz scope separation. |
| MilestoneEscrow | 21 Foundry: fixed funding proof/roles/terms/version, constructor graft/decimals, unauthorized actions, scope/replacement, exact deadline −1/equal/+1, partial dispute, zero/full/bounded award, resolver timeout/odd remainder/full-uint256 fallback arithmetic, exact transfer rollback, reentrancy, single payee/max durations, unsolicited funds, duplicate payouts. |
| Stateful invariants | Four total: two existing registry and two new settlement. Settlement checks per-tranche/milestone/global conservation, solvency with donations, fixed recipients/allocations, bounded awards, terminal immutability and unauthorized attempts. |
| Node | 49 total: shared codec/signature vectors, 20 evidence tamper/shape/scope checks, 8 new suite-dependency checks, existing deployment/tool-exit tests. |

## Actual local payment evidence

[protected-payment-e2e.json](protected-payment-e2e.json) records complete local deployment/transactions/block hashes and final balances. Chain is **Anvil 31337**, asset is synthetic six-decimal **MOCK**, GitHub transport explicitly `EXPLICIT_HTTP_MOCK_FIXTURE_NOT_LIVE_GITHUB`. Nine real local SMTP messages, five ephemeral signers, no public transaction.

| Fact | Actual observation |
|---|---|
| AgreementRegistry | `0x322813fd9a801c5507c9de605d63cea4f2ce6c44` |
| EvidenceRegistry | `0x4a679253410272dd5232b3ff7cf5dbb88f295319` |
| MilestoneEscrow | `0x7a2088a1bfc9d81c55368ae168c2c02570cb814f` |
| Escrow deployment | `0x86e20bf6a7536158c123cfb18e41ff032616de2f9f6d24962f55e64bfa67cb5c`, block 2737 |
| v1 activation | `0x2949901391510d9bc5cade5ecba79b7be8a9a131268ec306cbd451198af35688`, block 2752 |
| M1 funding | `0x1b2146f177dc766e66c84f25613e6b233d7e2934610dadf2210958a07d794939`, block 2756 |
| v2 activation | `0x0d986e8b4fc6ecbd60207901e3b6ad2217a1c4aa85c31c13850f9891f279d5c7`, block 2758 |
| M2 funding | `0x3f2ebb19ed81995281f203ac03e4136ed605e707af1c9de6a8cc59bd27b0fa5f`, block 2762 |
| Independent root verification | `0x8bd82c0af129c43b883bd11ccdf12db5d6fb52bd3c755d625508eed324d325d6`; integrityValid=true, anchorConfirmed=true, qualityOrAuthorshipProven=false. [Proof](payment-proof-anvil.json). |

M1 budget 180: allocations 72/63/45; the 63 tranche is disputed and resolver awards 40 with 23 refund, while 72/45 are paid independently. M2 was unfunded during amendment, changed to 50/40/30 and funded under v2. Its 40 tranche reaches signed 50% fallback: 20 payee/20 refund; other 50/30 are deemed accepted and claimed. Final payee totals **122/60/75**, client refund **43**, total paid **257**, funded **300**, outstanding **0**, escrow token balance **0** (all in mock-token units). Funded v1 terms stay unchanged; a double claim is rejected.

Receipts were actual canonical local facts when tested and remained readable after the Docker restart. Anvil is ephemeral; future recreation removes queryability. Isolated API test schemas are cleaned up, so the report is a transcript, not a persistent hosted demo. No local tx hash is Aevum explorer evidence. ASGI payment E2E plus Docker HTTP auth smoke is not a production wallet/browser payment acceptance test.

## Failures and corrections observed this turn

| Check | Actual issue | Correction / final evidence |
|---|---|---|
| First escrow compile | Solidity stack-too-deep in funding validation/storage. | Split validation/record/transfer helpers; reused exact existing memory ProtocolCodec. No viaIR or raised EVM target. Final 50 tests passed. |
| First source-worker checks | 3 failed / 6 passed: fresh inbox timestamps were compared against application clock, making jobs temporarily ineligible relative to DB defaults. | Queue eligibility/retry uses DB clock; corrected combined evidence/settlement/adapter run 32 passed, final full 151 passed. |
| First settlement fixture run | 6 failed / 17 passed: explicit FakeRPC lacked confirmations settings; verification safely returned unavailable. | Test fixture supplies real configured settings; final 20 API checks and complete E2E passed. |
| Formatting/lint | Long SQL/messages/imports, an unused E2E version and unstable long arithmetic formatting. | Formatted source and explicit whole/remainder independent fallback oracle; final Ruff/Forge format passed. |
| Invariant review | One random handler revert from uint8 index+1 overflow; invariant itself still passed. | Widened handler index arithmetic; rerun all 50 contracts with zero handler reverts. No production contract behavior changed. |
| Receipt review | Event-only confirmation did not cross-check all immutable stored tranche facts. | Added confirmed-state checks and a state-root tamper adversarial case; final complete 151 passed. |
| First final Next build | Native Windows worker exited 3221226505 (0xC0000409) during static generation after successful compilation/types. | Unchanged isolated retry passed full build. No product/source workaround or false initial pass claimed. |

Nonfailing warnings: one Starlette httpx TestClient deprecation; minimal Foundry invariant harness omits optional metadata getters (explicit targets/call tables prove execution); Playwright NO_COLOR/FORCE_COLOR warning. No security audit or production acceptance implied.

## Not run / still open

- **Actual Aevum deployment, faucet, activation, funding, anchor, payout/refund/dispute: not run; zero public transactions.** Three constructor eth_calls and temporary dependency overrides establish compatibility only. Need dedicated public deployer address, owner-controlled signing session, tQDAY gas and client official tUSD8. Never request private keys in chat.
- **Live GitHub App permissions/OAuth/webhook/readback:** not run. Credentials and owner-authorized installation/repository required; no registration or installation performed. Mock source data is labeled throughout.
- Continuous external-event log import, automatic reorg recovery, complete out-of-band agreement-manifest reconciliation, production raw retention/erasure/scanning/access audit/key rotation/backups, independent contract audit and hosted SMTP operations remain open.
- Production UI/visual approval, full TC01–21 end-to-end acceptance and P1 remain gated. Existing 37 exploration tests are not visual-direction approval.
- GitHub Actions results are not inferred from local tests. No merge, branch rewrite, hackathon submission or public application deployment performed.
