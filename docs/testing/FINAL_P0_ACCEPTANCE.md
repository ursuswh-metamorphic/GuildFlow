# Final P0 acceptance checkpoint — 2026-11-29

Baseline 3a5255939c111f08d666ce0ddafc1c0cad09f653 plus the changes in this review branch. **Overall P0 remains PARTIAL.** PASS below means the stated executed scope, not live acceptance of every integration. No AI implementation or additional public-chain broadcast occurred in this checkpoint. Update 2026-12-02: actual contributor OAuth/repository grant, SOURCE_VERIFIED PR ingestion, snapshot/canonical hashes, duplicate import and independent Merkle proof passed; [live details](GITHUB_LIVE_RESULTS.md). Fresh anchoring, new webhook delivery/revocation and real wallet-signing acceptance remain pending.

Latest 2026-12-02 update supersedes that earlier checkpoint: one actual public GitHub-source anchor is now independently confirmed, making 25 original transactions plus one new anchor. Project-grant revocation/import rejection/preserved evidence PASS. MetaMask bind is backend-verified; wrong-network test is manual owner-reported PASS. TC14 remains partial for fresh webhook delivery/deduplication and installation-level revocation; TC19 remains partial for the other real extension scenarios. No whole-P0 completion claim.

## Executed suites

Commands ran in the pinned NTFS development copy, with source from G:/GuildFlow. Independent suite counts must not be added to historical runs.

| Command | Actual result | Evidence |
|---|---|---|
| `GUILDFLOW_TEST_DATABASE_URL=<local DB> GUILDFLOW_RUN_CHAIN_E2E=1 .venv/Scripts/python.exe -m pytest -q` from backend | 181 passed, one Starlette warning, 356.28s; real PostgreSQL/SMTP/Anvil, no skips | [Python log](final-p0-python.txt) |
| `npm test` | 66 passed, including three proxy body-limit regressions | [Node log](final-p0-node.txt) |
| `npm run test:contracts` | 50 passed, zero failed/skipped; includes fuzz/invariants | [Contract log](final-p0-contracts.txt) |
| `npm run check:generated`, `npm run typecheck`, `npm run build`, `npm run format:check` | Passed | Current engineering checkpoint in STATUS.md |
| `ruff check backend`, `ruff format --check backend` | Passed; 99 files formatted | Current engineering checkpoint |
| `node docs/testing/phase3-browser-qa.cjs` with chain 44005 and final screenshot output directory | 24 screenshots; zero page errors, axe violations or horizontal overflow; actual SMTP/session/DB, synthetic signing provider | [Log](final-p0-visual.txt), [axe](../design/production/final/accessibility.json) |
| `node docs/testing/aevum-browser-read.cjs` | Six actual authenticated client/resolver views; zero page errors/axe/overflow, no transaction | [Log](final-p0-browser.txt) |
| `node docs/testing/frontend-states.cjs` | Injected outage/loading/disabled wallet/recovery passed | Fixture-based browser check; not a live outage |

## TC01–TC21

Test identifiers refer to docs/11_TEST_SCENARIOS.md. Solidity names are in contracts/test/MilestoneEscrow.t.sol unless specified. Every local PASS below is supported by the complete executed suites above.

| ID | Result and executed scope | Evidence / remaining limitation |
|---|---|---|
| TC01 | PASS local: five signatures, 180 total, 72/63/45 payouts | `testAllAcceptedFixedPayoutsAndDoublePayoutRejection`; live smoke uses 2 tUSD8, not 180 |
| TC02 | PASS local: substituted recipient/amount, missing signatures and invalid terms proofs rejected | Registry/Escrow tests; backend/tests/test_agreement_api.py |
| TC03 | PASS local: canonical bytes, snapshot mutation, sibling and scope mismatch rejected | Node evidence tests; test_evidence_adversarial.py; EvidenceRegistry tests |
| TC04 | PASS local: funded terms immutable across versions, prospective amendment allowed | `testBadProofOldVersionAndImmutableFundedTermsAcrossVersions`; test_payment_e2e.py |
| TC05 | PASS local and actual Aevum scaled smoke: partial dispute protects other tranches | `testPartialDisputeProtectsOtherContributorsAndResolverAward`; [public results](AEVUM_LIVE_RESULTS.md) |
| TC06 | PASS local: bounded 40-of-63 resolver award and permissionless fixed-recipient claim | Same Solidity scenario; public smoke uses a scaled award |
| TC07 | PASS local: duplicate funding/claims/terminal timeout transitions rejected | Escrow suite and test_settlement_api.py |
| TC08 | PASS actual Aevum: 25 receipts, runtime/bindings, evidence and final conservation | [Actual public receipts and links](AEVUM_LIVE_RESULTS.md), aevum-independent-verification.json; existing run preserved |
| TC09 | PASS local: wrong domain/chain/version and replay signatures rejected | AgreementRegistry suite; test_crypto_strictness.py |
| TC10 | PASS local: deadline minus-one/equal/plus-one and client-silence boundaries | `testSubmissionDeadlineMinusOneEqualPlusOne`, `testReviewAcceptanceBoundaryAndDeterministicLateDeemedAcceptance` |
| TC11 | PASS local: resolver window, fallback and odd-unit remainder | `testResolverWindowAndFallbackOddRemainder`; fuzz coverage |
| TC12 | PASS local: malformed arrays, malicious token/reentrancy and transfer rollback; conservation invariants | Escrow adversarial and invariant suites; no deliberately failing public transaction |
| TC13 | PASS local: session/CSRF, IDOR, guild/project ACL and role restrictions | test_auth_api.py, test_workspace_api.py, test_agreement_api.py, test_settlement_api.py |
| TC14 | PARTIAL live; actual OAuth/grant/numeric identity/SOURCE_VERIFIED/hash/Merkle/public anchor/project-disconnect checks PASS; local HMAC/replay/scope adversaries PASS | [Current live evidence](GITHUB_LIVE_RESULTS.md); fresh webhook delivery/dedup receipt and installation-level revocation remain unverified. Local project integration is intentionally disconnected after its test |
| TC15 | PARTIAL: local source/RPC/storage failure handling exercised | GitHub/evidence/readiness tests; hosted retention, deleted-source and off-host recovery acceptance pending |
| TC16 | PARTIAL: untrusted source remains inert evidence, no execution authority | Local evidence/export validation; AI suggestion/prompt-injection execution tests cannot pass because no AI exists |
| TC17 | PASS local simulated RPC/reorg adversarial integration and actual Aevum CURRENT readback | test_reconciliation.py, test_chain_verification.py; no claim of causing an actual public-chain reorg |
| TC18 | PASS local: size limits, hostile PR content and fixed-source readback; live Next proxy oversized body returns 413 | test_github_evidence.py, http-body.test.mjs; public webhook invalid signature returns 401 |
| TC19 | PARTIAL: real MetaMask bind backend-verified; wrong-network case manual owner-reported PASS; provider fixtures remain separate | [Bind evidence](browser-wallet-binding-20261202.json), [manual network case](browser-wallet-wrong-network-20261202.json). Extension EIP-712, transaction/balance/replacement/account-switch tests and independent rejection UI evidence remain incomplete |
| TC20 | PASS local: idempotency/races/revision conflicts and operator receipt-before-resume checks | PostgreSQL work-item/auth/settlement tests; test_aevum_operator.py; failure modes local, not induced public double spend |
| TC21 | PARTIAL: 24 current responsive screenshots and six actual-chain role views, zero automated axe violations | [Visual review](../design/production/FINAL_VISUAL_QA.md); extension/manual assistive technology and complete populated live GitHub flow pending |

## Required owner gates

Complete contributor OAuth and authorize only installation 187102220 / repository 1476520714 in the existing project settings. Then live collection, independent proof, a fresh scoped anchor and revocation can be exercised without changing terminal settlement history. Prepare a separate browser-only test wallet and identify its browser/public address; never import the six existing keystore keys. Public hosting, repository licensing/publication policy and hackathon submission require separate owner decisions. This document is not a P0 completion certificate.
