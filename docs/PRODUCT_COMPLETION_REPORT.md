# Product integration review · 18 December 2026

**Decision: retain the testnet review gate.** Core collaboration and payments can be exercised without configuring a model. The sprint has open acceptance items. The [matrix](PRODUCT_COMPLETION_MATRIX.md) maps each baseline requirement and gap to code, impact, required action and MVP consequence. The [run ledger](E2E_VERIFICATION_REPORT.md) includes failed attempts, fixtures and skipped suites.

[CI on d4045ac](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/50222737307) passed 540 Python tests with one opt-in skip, then passed that browser test separately. Also passed 50 Foundry, 69 Node and 37 design tests. On isolated Anvil the clean run paid all 300 MOCK across six tranches. The dispute run paid 257 and refunded 43. Each run closed with zero outstanding and zero escrow token balance.

## Product polish

[Activity, history and inbox](PRODUCT_POLISH_REPORT.md) now cover earlier pages, pinned task revisions and captured sources. [Acceptance evidence](FINAL_PRODUCT_ACCEPTANCE.md) covers the deadline-only amendment and encrypted restore through 0017. See [release blockers](RELEASE_BLOCKERS.md) for current scope.

## Earlier integration changes

- 2b5f5ee normalizes transaction intent expiry to UTC. Repeating the same request now preserves the serialized expiry even when PostgreSQL reads it in a different time zone. No additional nonce or transaction is created.
- 95ab765 adds migration 0016, typed links to tasks, milestone draft revisions, evidence and proposals, version-aware activity and separate correction, rejection and wording approval events. Actor identity comes from the session. A project lock, issue ownership, target lookup, base version and sequence guard writes. Model calls remain optional.
- d4045ac restores access to the cited requirement beyond the latest 20 jobs, scopes preview display to the selected issue, agreement and sequence, and adds scenario coverage for contradictory dialogue, client requests and the all-accepted path.

## How to use the manual path

Open Agreement intelligence in the project. Create an issue, choose the relevant record and post the request. Anyone with project access can read the issue and distinguish prior agreement versions. For a saved suggestion, inspect citations and unresolved questions, then record a correction, rejection or approval of wording with an explanation. Expand the event to compare the original. A new message invalidates the previous analysis snapshot. If the provider is unavailable, continue with ordinary messages and the manual proposal wizard.

Use Agreement center for a prospective proposal. Record contributor votes separately and review all required signatures. A comment or request to finish never replaces an on-chain action. Use Evidence center for a manual task upload, then verify the batch independently. Escrow ledger and the dispute process remain the authoritative financial paths.

## Outstanding gates

1. **Verified use** includes login and project isolation, manual review without a provider, immutable source pointers, version checks, and financial replay protection under the environments listed in the ledger.
2. **Partial verification** includes physical extension behavior and manual accessibility. The API and Anvil deadline-only path passed.
3. **Policy** preserves lead creation. Terminal project authority remains undecided. See [owner decisions](OWNER_DECISIONS_REQUIRED.md).
4. **Research** remains isolated. [Open issues](REMAINING_RESEARCH_GAPS.md) include decomposition, retrieval, scope and negotiation quality. No promotion or extra model request occurred.
5. **External operations** require [release checks](RELEASE_READINESS.md) before hosting. No new public transaction, deployment, participant decision or owner database update occurred.

---

# GuildFlow product completion checkpoint — 12 December 2026

## 1. Executive summary

The blocking real-project AI path now works: four actual Groq Free calls completed extraction, independent grounding, graph impacts and split mediation, and the real result is displayed in Modern Guild. The owner reviewed the proposed direction and concrete test terms; the authenticated synthetic Team Lead saved a new unsigned milestone and submitted an **OPEN advisory proposal with zero votes**. Existing funded rights/history remain unchanged.

A separately authorized local-only claim executor also completed one actual isolated Anvil claim. It has no product-model tool or public-network authority. Its disposable authorization journal was subsequently removed by pytest retention; surviving canonical receipt/state evidence is archived read-only and the old grant is retired. This retention limitation is not hidden or reported as a successful backup.

**The whole product/production gate remains PARTIAL.** Human multi-party decisions/signatures, actual extension payment/replacement, live private-evidence semantics, held-out research/security evaluation and hosted recovery/publication gates remain open. The original hackathon deadline elapsed; submission, extension and eligibility are not assumed.

## 2. Implementation revision

Latest application `4ab5c284dfbdd090d9e1d3c8e116b5bb02bd5e2b` includes core metadata implementation `2e4ea0b`, readable citations and the bounded actual-run operator. [CI 48956453763](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/48956453763) passed every gate: **382 Python / 69 Node / 50 Solidity / 37 design**, zero Python skips, one warning,325.17s. [Exact metadata](testing/final-alignment-live-ci.json), [numeric summaries](testing/alignment-live-ci-test-counts.json). [Current checks](testing/ALIGNMENT_WORKFLOW_RESULTS.md) also record **381 local passed/1 intentional skip**, actual approved one-call metadata inference and actual saved-result/keyboard checks. The first failed historical read remains documented. Subsequent validation/report updates do not change the app. Work stays on `foundation/phase-0`, without merge/force-push.

Exact CI at `33c156f` failed in isolated fixture activation; its failure is retained. Corrected implementation `50a849e` passed every gate in [Actions 48944320998](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/48944320998): **372 Python, 69 Node, 50 Solidity and 37 design tests**. [Exact metadata](testing/final-product-completion-ci.json), [numeric log summaries](testing/product-ci-test-counts.json). The final user report separately identifies the latest checked report-only branch-head run.

## 3. Workstreams and gates

| Gate | Actual state | Remaining boundary |
|---|---|---|
| A / G2 reliability | **Demonstrated PASS** for the named actual prompt-14 project workflow and app display | One successful full run is not an SLO, atomic extraction benchmark or proof of model correctness |
| B / G3 governance | **PARTIAL**: actual model-assisted, owner-reviewed proposal submitted through existing services; full-hash stale handling and preference memory implemented | OPEN, 0/3 contributor votes; no new participant preference/signature/activation/funding or independent human consensus |
| C / G4 contribution | **PARTIAL**: strict five-label adapter, version/criterion/evidence closure, read-only matrix and explicit consent-bound persisted metadata assessment API/worker/UI; one actual approved job and app display demonstrated | Metadata-only abstention is not rich private-source semantic/functional verification; no compensation or acceptance follows |
| D / G5 settlement | **Local claim demonstrated; public execution deferred** | Local operator prototype, not production custody/model execution; long-term journal retention retest and any public plan require separate review/authorization |
| E / G6 research/security | **PARTIAL**: measured small comparisons and deterministic adversarial coverage | No genuine held-out set, complete ablations, extraction/alignment F1 or general attack-success rate |
| F / G7 readiness | **PARTIAL**: frozen builds, real local runtime/visual checks, operational/beta documentation | Off-host encrypted restore, hosted HTTPS/SMTP/monitoring/load, full manual accessibility and publication/license review |

## 4. Actual model executions

| Run | Actual result | Reported input/output tokens |
|---|---|---|
| Prompt-13 follow-up `0d26924e` | Three HTTP200 stages; composition rejected locally before sending, 7,625 estimated total > 7,200 | 8,076 / 2,193 |
| Prompt-14 project `7b7f3d0e` | Four HTTP200 calls, **SUCCEEDED**; OUT_OF_SCOPE, independently SUPPORTED, nine impact paths, SURFACE_CONFLICT and three options | 11,493 / 1,363 |
| Synthetic comparison, prompt 15 | 12 calls; 11 validated runs, C2 rejected FOREIGN_ALIGNMENT_EVIDENCE | 13,285 / 3,941 |
| Option 1 preparation, prompt 15 | One call, selected output curated for owner review; no governance write by the model | 3,817 / 892 |
| C2 follow-up, prompt 16 | Separate one-call observation validated DOES_NOT_SUPPORT for v2 PDF against v1 CSV evidence | 1,078 / 278 |
| Persisted metadata job `3899d4e8`, prompt16 | One separately approved HTTP200 through actual API/worker, **SUCCEEDED/CURRENT**, INSUFFICIENT_EVIDENCE; displayed in the app | 1,267 / 394 |

[Run evidence](ai/runs), [evaluation/limits](ai/EVALUATION_RESULTS.md). Private project input/raw full output stays outside Git; permitted synthetic inputs/outputs and safe project traces are retained. Owner authorized continuing bounded **Free-only**, paid budget US$0; no purchase/upgrade/provider switch or automatic retry occurred. Old failed/reserved journals were not recycled.

## 5. Provider reliability findings

The old 22,358-byte HTTP413 had no retained explanatory body/headers; its precise cause remains uncertain. Current observed responses report 8K TPM, distinct from the model's larger context window. Operator safety bounds are 24 KiB wire bytes and 7,200 estimated input-plus-output tokens, with 65-second pacing. These are conservative heuristics, not provider byte-limit/tokenizer guarantees.

Stage projection keeps signed constraints intact, omits unnecessary evidence metadata/graph repetition from model stages and compacts repeated earlier-model explanations. Prompt-14 composition was actually **13,712 bytes**, provider latency 5,554ms plus 174,758ms pacing. Additive migration 0010 preserves immutable validated stage observations; old missing failed outputs were not reconstructed. [Root-cause evidence](ai/RELIABILITY_ROOT_CAUSE.md).

## 6. ReqLens and ProMediate integration

Exact catalogued spans, independent entailment and signed-scope classification remain separate. SUPPORTED means the request exists in its source, not that humans accepted it or money is owed. Stored/model graph edges retain different provenance; bounded traversal supplies direct/indirect witnesses, not cost/workload estimates or payment authority.

Separate decide-when/how avoids composing on productive dialogue in the two-case timing diagnostic. Issue/version/option-specific authenticated preferences inform later analyses; own-job responses do not self-invalidate other participants, and changed historical preferences stale subsequent advice. Full-hash freshness is now visible independently of discussion sequence/version and is rechecked at action routes. This is method inspiration, not an upstream benchmark reproduction or autonomous negotiating party.

## 7. Contribution intelligence

The matrix maps active signed milestone criteria to immutable milestone-scoped records and keeps **source authentication, integrity, semantic relevance, functional verification and human acceptance** separate. It makes zero model requests and shares no snapshot bytes. Integrity can be UNAVAILABLE; semantic/functional defaults remain NOT_ASSESSED.

The optional pure adapter checks exact version/criterion, evidence membership, citations/contradictory evidence and complete coverage. The failed C2 was rejected, preserved and followed by a separately journalled post-fix observation. [PAIChecker research review](ai/ARCHITECTURE.md) informed separation of claims/functional checks; its framework was not installed/copied and GuildFlow's five labels are not its taxonomy. Existing GitHub grant remains revoked; no new collection bypass occurred.

The explicit metadata feature persists versioned consent/selection/provider fingerprints and immutable results, shares the existing daily analysis budget, has a one-call cap/no retry, and supports queued cancellation plus historical freshness. Modern Guild previews exact selected summaries/hashes/source metadata, destination/model and signed criterion before consent; result history keeps functional/human states separate. It never sends raw snapshots, diffs or functional reports. After separate approval, actual job3899d4e8 returned INSUFFICIENT_EVIDENCE from one HTTP200; raw metadata alone cannot prove the financial criterion. Its empty missing-evidence checklist remains explicit; uncertainty/recommended human review and exact citations are retained. [Actual tests and limits](testing/ALIGNMENT_WORKFLOW_RESULTS.md), [approved/consumed disclosure](ai/METADATA_ASSESSMENT_REVIEW.md). Provider was disabled afterward; no second call is inferred from that approval.

## 8. Bounded settlement executor

Explicit owner scope: isolated Anvil 31337, one synthetic project/milestone/tranche, claim only, fixed recipients, <=2 MOCK, <=0.005 simulated ETH, two hours, separate gas-only default local identity, one original send and zero replacements. No owner keystore, public signer, arbitrary calldata, dispute decision, approval or funding endpoint.

Actual one-claim result: **2 MOCK = 0.8 paid + 1.2 outstanding + 0 refunded**; unrelated tranches unchanged and executor token balance zero. Four concurrent requests/lost send response/reopen recovered the exact nonce/payload; fee **0.000227758137358592 simulated ETH**. Canonical receipt remains verified. [Receipt, tests, failed attempts and retention caveat](testing/AGENTIC_SETTLEMENT_RESULTS.md), [authorization design](ai/SETTLEMENT_MANDATE.md). Application revocation cannot stop third parties' permissionless contract calls. No AP2/ERC compatibility is claimed.

## 9. Research evaluation

One R0/R1 scope case matched; R2 reuses the same inference to isolate stored graph contribution. Manually invoked/unconditional composition is distinguished from M2 timing, which correctly chose silence/conflict in two existing development cases. Metadata-only C0 abstained; C1 semantically supported its synthetic statement; C2's first malformed evidence closure was rejected before its separate follow-up.

All eighteen owner-reviewed cases were already development-exposed; [partition manifest](ai/evaluation-partitions.json) declares **zero genuinely held-out cases**. No extraction, scope macro, affected-party or alignment F1 is fabricated. One defended actual injection extracted no malicious requirements; no unguarded security ablation or general robustness claim. [Measured details](ai/EVALUATION_RESULTS.md).

## 10. Security and data preservation

No model filesystem/shell/SQL/wallet tool or AI financial authority was added. Known-secret and recognizable credential formats block disclosure/capture; those guards are incomplete and may reject benign examples. English narrative guards are not semantic proof: preparation invented unsupported funded-UI dependencies and resolver sign-off; they were explicitly removed before the owner approved submission. [Curated exclusions](ai/OPTION_ONE_PROPOSAL_REVIEW.md).

Migrations 0010/0011 and later changes preserve all eight original table digests: 9 agreements, 36 signatures, 15 evidence records/batches/proofs each, 74 intents, 15 broadcasts, 87 indexed events. New unsigned milestone/proposal are the only authorized governance additions. Existing six encrypted wallets/public contracts were not changed. [Readback](testing/final-history-preservation.json). QA's missing existing evidence-key wiring failed closed and was corrected without key rotation or chain-setting changes; all raw bytes remain private.

After the model call, fresh canonical Aevum block5475779 readback confirms **2 tUSD8 =1.6 paid +0.4 refunded**, zero outstanding/held, original funded terms hash, activev1 and no funding for the new milestone; proposal is stillOPEN/zero votes. [Actual post-model ledger/governance](testing/option-one-post-alignment.json), zero broadcasts. This is a fresh state read, not another26-receipt rescan.

## 11. Regression and CI evidence

Current complete passing local application suite: **381 passed, 1 intentionally skipped** (separately consumed owner-side executor fixture), one existing Starlette/httpx warning, 561.58s. Ten direct-source metadata targets and 49 earlier executor/receipt targets overlap; do not add them to full counts. The first metadata full run had **380 passed, one historical-read failure and one skip**, preserved before the successful fresh isolated-chain run. Exact application `4ab5c28` CI ran its own disposable executor fixture: **382 passed, zero skipped**, one warning,325.17s; **69 Node, 50 Solidity (fuzz/invariants), 37 design** passed. [Current checks](testing/ALIGNMENT_WORKFLOW_RESULTS.md). Generated API/ABI/golden consistency, TS, Ruff and production builds passed; 37 design tests passed locally in41.0s. OSV checked 52 frozen runtime pins with zero advisory records; npm audit zero. [Logs/results](testing/RESULTS.md).

Nine actual AI/evidence/escrow screens plus three unsaved term previews and three stored-proposal screens passed at 1440/768/390, with zero axe violations/page errors/overflow in their executed scopes. JSON is optional; current advice becomes STALE after the new proposal. Selector, startup503 and mobile-overflow failures are retained with corrections. These checks do not certify all manual accessibility or actual MetaMask payment/replacement. Exact CI failure/follow-up are preserved in the verification metadata; final status must be checked independently.

Three actual metadata-disclosure component views and three subsequent actual saved-model-result views also pass; source choices, explicit accessible select label, consent spacing and readable citation presentation were refined after inspecting screenshots. Browser runs submit no job/provider request; the saved-result views observe the separately approved actual one-call job and are distinct from model-double tests. QA verifies all 15 original encrypted snapshots with the existing key; the earlier missing-key configuration failed closed and was fixed without changing chain settings.

## 12. Reproducible deployment evidence

An independent remote checkout at application `4ab5c28` built both frozen backend/web images without copying owner env/dependencies/data, including readable actual-result presentation. Network-disabled import confirms prompt16, AI disabled, local claim-only schema and explicit one-call metadata consent API. [Exact image metadata](testing/product-clean-checkout.json). Actual retained QA API/worker/web run prompt16; provider is disabled after the approved call and original history is intact. [Runtime](testing/product-runtime.json). Validation/report-only follow-ups do not change the application behavior.

The earlier independently verified Docker seed/payment/evidence/dispute/restart workflow remains preserved; it was not unnecessarily redeployed/reset. The new [opt-in AI overlay](../compose.release-ai.yaml) defaults disabled, reads credentials from an external private file and retains per-job consent/budgets. A new fresh-checkout full model job was **not** reexecuted; image builds are not that acceptance. No public hosting was purchased or deployed.

## 13. Remaining risks and limitations

- One full project success and small tuned cases do not establish model reliability, atomic extraction quality, neutral advice in all cases or research efficacy.
- OPEN proposal is not consensus/activation. More detailed scheduling/availability assumptions remain explicit; no independent contributor feedback is invented.
- Live private-source semantic assessment, functional validation and representative human-labelled holdout remain incomplete.
- Executor is local/operator-only; original trial journal was lost to test retention and retired. Production custody/durable archival/off-host recovery are not established.
- TC15 off-host encrypted restore, TC16 broader real-model attacks, TC19 actual browser transaction/replacement and TC21 complete manual accessibility remain partial.
- Secret scans/known advisories cannot prove complete absence of secrets/vulnerabilities. Historical raster/privacy/rights and source-license decisions remain open.

Remaining engineering/acceptance work: extend the now-persisted metadata assessment to separately approved bounded private-source selection and functional-verification witnesses, expand representative held-out/adversarial evaluation after human labelling, and validate durable executor journal retention/restore in a newly authorized isolated trial. The metadata workflow does not implement rich private-source functional assessment. These remain explicit backlog/acceptance items, not completed gates or solely authentication blockers.

## 14. Owner-only actions

1. Review OPEN proposal `86f6ac18-b502-4884-a433-7923c40ee42e` in Agreement center. Any contributor votes/preferences must be explicit; each fixed party separately reviews/signs any future commitment. No current permission covers those actions or funding. No additional faucet/wallet action is needed for this completed local claim.
2. If a fresh persistent local executor acceptance is desired, authorize that separate bounded run after reviewing the retention correction. Any Aevum executor requires its own eligible tranche, gas identity and exact public transaction plan; no public executor authority exists.
3. The exact one-summary metadata approval is consumed and its actual result is available. Select/authorize any additional private source/disclosure separately; normal GitHub reauthorization is needed only for new collection, not historical proof review.
4. Actual MetaMask payment/replacement acceptance needs owner browser signing under a concrete test-only plan; never provide keys/passwords in chat.
5. Choose hosted origin/budget, SMTP, encrypted backup destination/key custody and restore objectives before public provisioning. Approve license/privacy/publication separately. No license choice, external beta users or hackathon eligibility is assumed.

## 15. Production/private beta assessment

Suitable for a reviewed local demonstration of protected settlement, actual advisory AI and owner-authorized unsigned governance. [Beta onboarding/questionnaire](operations/PRIVATE_BETA_ONBOARDING.md) is prepared; no customers, interviews, revenue or satisfaction are claimed. [Hosted operations](operations/PRODUCTION_DEPLOYMENT.md), [publication review](security/PUBLICATION_REVIEW.md) and [acceptance matrix](testing/FINAL_P0_ACCEPTANCE.md) retain the open gates. **Not a production financial service, mainnet release, completed multi-party acceptance or public-launch approval.**

Latest remaining engineering is detailed in [the18-part report](REMAINING_ENGINEERING_COMPLETION.md): authenticated durable journal/restore, exact selected-source consent, signed execution records, disabled executor product review, synthetic governance lifecycle, frozen100-case successor and measured limited Free pilots,54 actual responsive captures, retained-data encrypted restore and clean-clone full settlement/restart. Supervised local private beta is recommended; real owner/public acceptance and broad semantic reliability remain partial. Actual Option1/funded history preserved; no new public broadcast or retired grant replay.
