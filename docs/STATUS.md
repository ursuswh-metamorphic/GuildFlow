# GuildFlow status — 2026-11-29 ICT

## Browser OAuth continuation — 2026-12-02 ICT

Verified one linked contributor GitHub identity and zero active project repository grants. Found the actual UI defect behind repeated incomplete grants: the repository form ignored the authorizationURL returned by POST. It now navigates to the existing OAuth URL. Production Docker web build and TypeScript check passed; two controlled browser regressions passed (successful redirect, 403 remains on form). This is not live consent acceptance. Initial browser fixture attempts failed because their mock sync/settlement DTOs were incomplete; corrected fixtures passed. No permissions or financial rules weakened.

Restarted existing local database/Mailpit/API/worker, readiness 200 and migration 0007; no volumes deleted. The unrelated Excalidraw server occupies localhost:3000, blocking GuildFlow web startup. Await owner release of that port; do not stop the unrelated app or change OAuth callback silently. An isolated web image on localhost:3001 was used only for fixture regression testing. [Exact owner instructions](operations/P0_BROWSER_OWNER_SETUP.md).

Actual API preparation created/reused an unsigned prospective milestone and task for synthetic PR #1; [public checkpoint](testing/live-github-acceptance.json). Collector attempt remains safely gated by zero repository grants. No SOURCE_VERIFIED record, new public anchor or MetaMask signing acceptance claimed. Previous commit 6ee8c17 CI has now been verified completed/success: https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/46277283919. Current revision CI is separate. P0 remains PARTIAL.

## Final P0 hardening checkpoint — PARTIAL

Reviewed the preserved Aevum deployment and all remaining A–H workstreams. Fixed a verified Next proxy memory-exhaustion path: request bodies are now streamed with an enforced 256 KiB quota before forwarding. Three regression tests pass; rebuilt localhost web returned actual 413 for an oversized body. Contracts, existing wallets and terminal history unchanged; no new public transactions or AI implementation.

Actual current checks: **181 Python passed** (real PostgreSQL/SMTP/Anvil, no skips), **66 Node passed**, **50 Solidity passed**; generated artifacts, typecheck, Next production build, Solidity formatting and Ruff pass. Final responsive browser run produced 24 screenshots with zero page errors/axe violations/overflow; six actual Aevum client/resolver views also pass. These are separate scopes, not additive historical counts. Local isolated dump/restore succeeded. Limited history scan covered 764 blobs with no configured secret-pattern candidates; npm/pip advisory scans reported no known vulnerabilities.

[TC01–TC21 acceptance matrix](testing/FINAL_P0_ACCEPTANCE.md), [engineering security review](security/P0_SECURITY_REVIEW.md), [visual checkpoint](design/production/FINAL_VISUAL_QA.md), [hosted preparation](operations/PRODUCTION_DEPLOYMENT.md), [demo runbook](operations/DEMO_RUNBOOK.md), [AI integration map](architecture/AI_AGENT_INTEGRATION_READINESS.md). Overall P0 remains PARTIAL: contributor OAuth/exact-repository grant and live SOURCE_VERIFIED/anchor/revocation acceptance, real browser-only wallet testing, hosted operations and final CI/fresh-clone verification remain open. No public app hosting or hackathon submission performed. Owner prompts for OAuth and a separate browser wallet remain pending.

## Actual Aevum integration — verified PASS

Owner-authorized run completed **25 confirmed public Aevum transactions**: six-wallet gas/token distribution, all three deployments, five-party agreement activation, three evidence anchors/submissions, 2 tUSD8 escrow funding, acceptance, partial dispute, bounded resolver award, claims and refund. **2 = 1.6 paid + 0.4 refunded**, escrow/outstanding/allowance zero. Actual total fee **0.007007585 tQDAY**; all initial 5 tUSD8 and 1 tQDAY reconcile. Six existing encrypted wallets stayed unchanged. Actual deployment manifests are under deployments/aevum; local API/worker now use their addresses/hashes on 44005. G1 is closed.

Independent Node public readback passed all receipts, runtime/bindings, JCS/terms commitments, three proofs and exact balances. Continuous indexer reached CURRENT. Real authenticated browser client/resolver checks passed six responsive screenshots with zero axe violations/page errors/overflow. Fifteen operator adversarial tests passed, and CI on c50d848 succeeded. [Actual receipts, addresses, explorer links, commands and limits](testing/AEVUM_LIVE_RESULTS.md). GitHub contributor OAuth/source verification and MetaMask extension failure UX remain pending; P1 has not started.

## Earlier Phase 3 foundation checkpoint — preserved evidence

The actual Aevum acceptance above supersedes this earlier local checkpoint. Modern Guild remains approved; P1 is deferred. Phase 3 is **partial**; actual Aevum deployment and the core payment smoke are verified above.

- Guided agreement, milestone/revision, allocation, scope-change and party workflows replace required JSON authoring. JSON inspection is optional. Scoped dispute narratives are shown side by side with independent commitment checks and explicit draft/chain labels. Wallet review adds native-balance and simulation preflight without changing financial authority.
- Continuous bounded event backfill, receipt/canonical-block checks, durable checkpoints, idempotent observations, reorg rewind/replay and external activation reconciliation are implemented. Original confirmation facts stay immutable; canonical projections may recover. Unknown external prose requires exact manifest import. Historical activation locks survive reorgs, including missing manifests. See [ADR 0005](architecture/adr/0005-canonical-projections-and-reorg-history.md).
- Full actual local suite: **166 pytest passed**, **63 Node tests passed**, **50 Solidity tests passed**. Actual backend/Anvil payment conservation: 300 mock tokens = 257 paid + 43 refunded, outstanding zero; 38 canonical events indexed. Browser/Anvil flow: 2 mock tokens = 1.6 paid + 0.4 refunded, outstanding zero. These are local test tokens, never Aevum results.
- Authenticated browser QA captured 24 screens at three widths, zero page exceptions and zero automated axe violations. Populated resolver and transaction-recovery reads also passed. Real MetaMask rejection/network/replacement tests remain pending; wallet fault tests use explicit provider fixtures.
- Owner-approved private GitHub demo repository and App are live. Installation is restricted to that repository; only Metadata/Pull requests read permissions are granted. Actual PR #1 App readback passed; one authentic encrypted webhook was processed UNMATCHED. Contributor OAuth/repository grant, task binding, live source-verified batch/proof and revocation checks remain pending.
- Fresh Aevum read-only preflight passed all three constructors with Solidity 0.8.30 / Paris / OZ 5.4.0. Owner completed six encrypted Foundry wallets outside Git. Protected NTFS ACLs and hash-bound public addresses passed; actual Aevum block 4429815 showed all six EOAs with nonce zero and zero tQDAY/tUSD8. Public addresses and exact faucet actions are in owner operations. No password, private key or seed was collected. Faucet receipt and testnet broadcast authorization are now verified above; owner local unlock and the complete actual flow are now verified above.

Exact commands, final guard regression results, failed attempts and evidence boundaries: [Phase 3 results](testing/PHASE_3_RESULTS.md). Unavoidable next actions: [owner setup](operations/PHASE_3_OWNER_ACTIONS.md). Owner has now authorized the bounded testnet run above.

Historical unsigned registry preparation (before the faucet) stopped at the balance gate: 1,454,289 buffered gas × 1 gwei = 0.001454289 tQDAY, deployer balance zero. This cost covers only AgreementRegistry; later constructors require actual confirmed predecessor manifests. No predicted address is a deployment claim.

**Evidence and Protected Settlement slice implemented and locally verified.** Review branch: `foundation/phase-0`; remote: https://github.com/ursuswh-metamorphic/GuildFlow.git. Started from `8a99c169a70e4446922a691f184a1a64f0070b33`. G0 remains partial, G1 is closed by the actual Aevum payment smoke, and G-DESIGN is closed after owner approval of Modern Guild. The Modern Guild frontend is integrated with local services; P1 remains deferred.

## Design approval — 29 November 2026

The owner selected Concept C — Modern Guild (assembly) and authorized production frontend integration. Root DESIGN.md is finalized against the original typography, color roles, dispatch layout and survey illustration. G-DESIGN is closed. G-UI validation is recorded in the frontend report. Prior sprint and MCP entries below retain their historical scope.

## Completed

### Modern Guild frontend and actual local integration

- Implemented the approved identity in Next.js with shared tokens, original terrain art, Barlow Condensed/DM Sans typography, responsive navigation and reusable forms/dialogs. Added actual login/session/CSRF, binding, guild/project/task/milestone, agreement/governance, evidence, escrow/client, resolution and GitHub/settings surfaces. Generated API DTOs are reused; wallet signing recomputes manifest/terms/domain commitments.
- Linux production build and host typecheck passed. Browser checks passed real SMTP/session/wallet/guild/project workflows, 24 responsive default screens, injected session outage/recovery, zero page exceptions/overflow and the landing axe scan (0 violations, 22 rules passed). Final request recovery and resolver reads passed at desktop/tablet/mobile. There are 34 PNGs including intermediate failure evidence.
- Actual Anvil 31337 integration passed agreement activation, evidence upload/batching/anchor/submission, browser inclusion/anchor verification, client acceptance and separate claims, one bounded resolver decision and payout. Final 2.000000 mock tokens funded = 1.600000 paid + 0.400000 refunded; outstanding zero. Receipt hashes are in [frontend-chain.json](testing/frontend-chain.json). No Aevum broadcast occurred.
- Fixed a strict UUID response serialization error exposed by a recorded dispute in the UI. The PostgreSQL-backed settlement API suite passed 21 tests, zero skips after test DB configuration. Financial business rules and smart contracts were outside this fix.
- The local production application runs at http://localhost:3000. Phase 3 guided authoring and inline case narratives supersede the original JSON/export limitations. Actual Aevum deployment/receipts, contributor OAuth grants and broader wallet-extension/assistive-technology review remain. [Frontend results](testing/FRONTEND_RESULTS.md); [visual QA](design/production/VISUAL_QA.md).


### Historical visual exploration sprint v2 — subsequently approved as Modern Guild

- Completed the [three-direction interactive review](design/v2/DESIGN_REVIEW.md) under `docs/design/v2/` using one synthetic project. Each direction has eight product screens, a moodboard, proposed tokens and a draft DESIGN.md. [Weighted recommendation and tradeoffs](design/v2/CONCEPT_COMPARISON.md).
- Made 66 new native MCP research calls across Refcat, Inspo and Made Good Designs. Two Refcat flow-list calls returned transport errors. Inspected returned images and selected 27 references with source, ID, observations, adaptation and access limits. [Research evidence](design/v2/RESEARCH_EVIDENCE.md).
- `node docs/design/v2/qa/check.cjs final` passed after screenshot-driven refinements. Captured 96 screenshots at the requested desktop/tablet/mobile sizes. Final run recorded 27 state recoveries, zero page errors, zero external requests and zero horizontal overflows. Minimum among 189 sampled text contrast ratios was 5.05:1. [Commands, intermediate failures, screenshots and scope](design/v2/VISUAL_QA.md).
- Design recommendation is Collaborative Studio. G-DESIGN awaits explicit owner selection. The prototype uses local in-memory state, simulated transactions and a synthetic clock. Production frontend, backend, contracts and root DESIGN.md were outside this sprint.

### Design research MCP setup and validation — 2026-11-29 ICT

- Added the official Refcat, Inspo and Made Good Designs endpoints to private user Codex configuration after local backups. Preserved all original configuration bytes/unrelated parsed settings. At the user's explicit request, stored the supplied Refcat key in ignored, untracked `.env` and the private Windows user environment; no credential or backup is in Git. Found Rhythime's prior MCP evidence in hidden visual worktrees, without reusable connection configuration.
- Actual Codex discovery: Inspo 15 tools, MGD `/core` 24, Refcat 18 with bearer authentication. **All three retrieved genuine relevant research.** There were **46 calls: 35 successes, one initial pre-key authentication rejection, ten authenticated Refcat service errors**. Public-provider successes: 28; authenticated Refcat successes: seven. Some broad results were weak; MGD dispute search returned zero. Actual screenshots from all three were inspected.
- Refcat is **operational with screen/flow search degraded**. Eight representative screen queries returned `Both search sources are unavailable`; facets/payment-flow search returned an internal-host DNS error. Official fallback `search_apps("Linear")` → app/flow lookup → unlocked screen succeeded: web catalog 1,142 screens/262 flows; onboarding 25 steps, zero locked; Projects five steps, four locked. Retrieved a real workspace-creation image plus 27 OCR elements. Locked screens were not accessed; Projects entry returned metadata without an image. OAuth was investigated earlier but API-key authentication is the working route. No further account/payment action is needed for validated lookup; reopen desktop Codex to inherit the user variable.
- Created [MCP_SETUP.md](design/MCP_SETUP.md), [MCP_CAPABILITIES.md](design/MCP_CAPABILITIES.md), [MCP_VALIDATION.md](design/MCP_VALIDATION.md) and [sanitized evidence](design/MCP_VALIDATION_DATA.json). Updated the historical reference matrix with current status. No production frontend, approved design file, application code, generated interface or business rule changed. G-DESIGN is closed by the subsequent owner selection recorded above.
- Exact commands, failures and alternatives are in the validation report. `python C:\Users\USER\AppData\Local\Temp\guildflow_mcp_docs_check.py` **passed**: all 46 call outcomes reconciled; tool counts 15/24/18; no write/export calls; 11 local Markdown links/fences; credential/private-key/OAuth-state/raw-image pattern scan; exact-key absence from reports/staged changes/config; ignored/untracked `.env`; matching private environment; official endpoints/unrelated-config preservation; `git diff --check`. Application/build/contract/browser suites were not rerun because application code/design artifacts are unchanged; earlier counts below belong to their original implementation run.

### Evidence and Protected Settlement implementation

- Implemented immutable EvidenceRegistry with project/milestone/contributor/root scope, contributor/self-anchor or fixed optional operator, idempotent first-anchor facts and no payment authority.
- Implemented MilestoneEscrow: exact active-version terms proofs, per-contributor tranches, immutable funded terms/recipients/timers, scoped submission, client acceptance, independent disputes, bounded resolver awards, deterministic review/submission/resolver timeouts, permissionless fixed-recipient claims and exact atomic transfers. No owner override, arbitrary withdrawal, upgrade or AI execution.
- Added verified funded-state amendment adapter at freeze/sign/activation preparation. Funded milestone bodies and shared scope remain pinned forever; unfunded work may change through unanimous signatures. Missing/unconfirmed/malformed funding facts fail closed. C01/D01 remain unchanged.
- Added scoped GitHub App PR collector, OAuth state/PKCE numeric identity mapping, repo-grant verification, short-lived read-only tokens, HMAC durable delivery inbox, dedup/retry/revocation handling and encrypted immutable snapshots. Live GitHub credentials/installation are not configured; tests use explicit source HTTP fixtures.
- Added own-contributor evidence uploads/batches/proofs, independent JS schema/hash/Merkle/anchor verifier, private snapshot/export APIs and canonical reason/decision documents. Source verification, integrity and acceptance remain separate.
- Completed task/milestone/proposal/vote APIs with revisions, immutable proposal payload/electorate, advisory strict-majority votes and exact proposal/candidate binding. Task ACCEPTED never changes financial acceptance.
- Added unsigned settlement intents and verified canonical receipt/event/tranche confirmation. Live settlement views are pinned confirmed-block reads; chain observations preserve orphaned history. Continuous external-log indexing is still open.
- Updated relevant specs, ADR 0004, generated API/error types and real contract ABIs, migration head 0005, CI ordering, local suite deployment and operator setup. Rebuilt local API/worker without recreating Anvil.
- Prepared sequential actual Aevum deployment tooling for registry → evidence → escrow. Dependent preparation requires confirmed predecessor receipts/code/constructor bindings. Solidity 0.8.30 / Paris / OpenZeppelin 5.4.0 stays pinned. Tools do not sign or broadcast.

## Actual validation

**151 pytest, 49 Node, 50 Solidity and 37 Playwright tests passed**, zero skipped/failed in final runs. Contract coverage includes 1,280 fuzz cases and four stateful invariants at 128 runs / 4,096 calls each (16,384 total calls), zero final handler reverts. Python has one Starlette TestClient deprecation warning.

The payment E2E used actual PostgreSQL/migrations, nine SMTP deliveries, five ephemeral synthetic signers, a separate activation relayer, all three actual Anvil contracts and a MOCK token. It activated v1/v2, funded two milestones, anchored six contributor roots, exercised partial dispute/resolver award and absent-resolver fallback, and confirmed claims. **300.000000 mock-token units funded = 257.000000 paid + 43.000000 refunded; outstanding and escrow balance zero.** Independent JS verification confirmed inclusion and a real canonical local anchor; it did not reauthenticate GitHub authorship.

Selected actual **Anvil 31337** hashes:

- Escrow deployment: `0x86e20bf6a7536158c123cfb18e41ff032616de2f9f6d24962f55e64bfa67cb5c`.
- First funding: `0x1b2146f177dc766e66c84f25613e6b233d7e2934610dadf2210958a07d794939`.
- Independently verified anchor: `0x8bd82c0af129c43b883bd11ccdf12db5d6fb52bd3c755d625508eed324d325d6`.

These are local receipts, never Aevum explorer evidence. Full deployment, block hashes, transactions and balances: [payment report](testing/protected-payment-e2e.json), [proof](testing/payment-proof-anvil.json). The Anvil state remained intact after container restart and proof revalidation. Its test schemas were removed; reports are historical evidence and Anvil remains ephemeral.

Actual Aevum read-only preflight passed all three constructors against chain 44005 and official six-decimal tUSD8. Temporary state-override dependencies are simulations, not deployed addresses. **Aevum transactions: zero.** [Preflight](testing/aevum-suite-preflight.json).

Ruff/format, uv dependency compatibility, generated drift, TS types, Next foundation build, contract format and npm audit (0 advisories) passed. An initial native Windows Next worker crashed; unchanged isolated retry passed. Real Docker HTTP/SMTP/RPC smoke and optional private-S3 authenticated round-trip/anonymous 403 passed; public DB is 0005. Existing design explorations passed browser checks without approving the visual gate. Exact commands, failures and evidence: [RESULTS.md](testing/RESULTS.md).

## Requirements and remaining limits

1. **Real Aevum:** owner-controlled dedicated test EOAs, public deployer address, faucet tQDAY for gas and official tUSD8 in the client wallet are required. Prepare fresh unsigned transactions from a clean committed matching build, then sign locally only when deployment is authorized. Never send private keys/seed phrases in chat. No faucet claim/public deployment occurred. [Deployment guide](operations/AEVUM_DEPLOYMENT.md).
2. **Live GitHub:** authorized App/repository installation, read-only grants, operator credentials, exact callback and reachable authenticated webhook endpoint need a real smoke. No App was registered/installed or external message sent. [Setup](operations/EVIDENCE_PROTECTED_SETTLEMENT.md).
3. **Reconciliation:** API-confirmed observations and fresh state exist; complete external log backfill, continuous indexer and automatic reorg recovery do not. Out-of-band agreement activation/missing original manifests need reconciliation before amendments. Single-RPC trust and two-confirmation minimum are not proven Aevum finality.
4. **Storage operations:** synthetic data only. Snapshots use private PostgreSQL AES-GCM; text uploads are 64 KiB and source snapshots 256 KiB. Production retention/erasure, malware scanning, general evidence-access audit, key rotation/backups and independent contract review remain open. Optional S3 smoke is separate infrastructure.
5. **Visual gate/P1:** three concepts and draft DESIGN.md still await explicit approval. Production UI is untouched. P1 stays deferred until the core intended Aevum payment flow is evidenced. Complete TC01–21 and production security/fairness/legal enforceability are not claimed.

## Next implementation steps

Review the committed settlement contracts and local evidence. Complete owner-authorized Aevum sequential deployment and small real payment/partial-dispute/timeout flows with actual confirmed receipts and measured conservation. Verify live GitHub OAuth/permissions/readback with an authorized synthetic repository. Then complete external-event/reorg reconciliation and bounded storage operational controls. Frontend waits for approved visual direction.

## Publication

Implementation, generated artifacts, specifications and results were committed as `5bf78ae2c423fb09314dd717cad797adb6616dd1` and pushed successfully to `origin/foundation/phase-0`. Local HEAD and `git ls-remote origin refs/heads/foundation/phase-0` both matched that SHA; the working tree was clean. This publication note is a subsequent documentation-only commit, also pushed and checked. GitHub CLI is unavailable, so remote Actions outcome remains unverified. No merge, history rewrite, public-chain deployment or application publication occurred.
