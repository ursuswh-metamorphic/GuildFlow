# Actual Groq Free Plan run — 9 December 2026

The owner confirmed Free Plan and explicitly approved the named test project's scope, role/ID, task/milestone, evidence/proposal metadata and synthetic mobile/calendar request being sent to `https://api.groq.com/openai/v1`, model `openai/gpt-oss-120b`. The allowance was explicitly reallocated to **7 project requests + 4 wholly synthetic requests**, with **US$0 paid spending authorized**. All 11 requests have now been used; no more calls are authorized by this run. Account tier is owner-reported, not independently authenticated by the agent. No plan upgrade/payment was performed and no billing receipt was inspected.

## Actual model outcomes

| Run | Requests | Actual outcome |
|---|---:|---|
| Project prompt v2 | 1 | FAILED `INVALID_SOURCE_SPAN`; model-authored quote/offsets did not match the frozen source. [Recorded failure](phase4-groq-smoke-first-failure.json). |
| Project prompt v3 | 2 | Exact citation handles passed extraction/grounding validation, then the third stage hit local `CONTEXT_LIMIT` before HTTP. [Recorded failure](phase4-groq-smoke-second-failure.json). |
| Project prompt v4 | 3 | Lossless citation deduplication passed the local size check; Groq rejected the third HTTP request with **413**, safe retry metadata 6 seconds. No automatic retry. [Recorded failure](phase4-groq-smoke.json). |
| Small synthetic B2, prompt v4 | 3 | Actual extraction correctly returned `OUT_OF_SCOPE`, but grounding incorrectly judged the request against signed scope instead of its cited request. The when-stage returned citation handles in `sourceIds`, rejected by policy. Entire B2 result FAILED; no successful pipeline/consensus claimed. [Actual synthetic inputs and raw stage outputs](../ai/runs/groq-b2-free.json). |
| Synthetic grounding clarification, prompt v5 | 1 | Schema/coverage valid, but semantic grounding still incorrectly returned `CONTRADICTED`. This is **not a model-quality pass**. [Actual output](../ai/runs/groq-grounding-followup-free.json). |
| Project single-source diagnostic, prompt v6 | 1 | `SUPPORTED` for the exact approved request after isolating grounding from prior scope conclusions. Candidate is a **verbatim operator diagnostic, not AI extraction**. This demonstrates one source-entailment check, not the full product workflow. [Public summary](phase4-project-grounding-diagnostic.json). Raw project input/output remains ACL-protected outside Git. |

[Computed request/token/account-evidence summary](phase4-groq-budget.json). Known token counts exclude missing usage on HTTP 413; they are not a complete billing measurement. No extraction F1, aggregate scope score, intervention accuracy or successful B0/B1/B2 comparison is published. The 18-case label set remains single-owner-reviewed, not independently adjudicated. No simulated participant decision or consensus was inserted.

## Corrections implemented from observed failures

- Exact enumerated citation handles resolve to immutable source ID/Unicode offsets/quote. Unknown/augmented handles fail. The public citation shape and existing policy gates remain unchanged.
- Caller-selected `maxProviderRequests` is a strict 1–4 per-job cap, bound to idempotency and enforced before HTTP. The manual continuation journal preserves failures and the explicitly authorized aggregate project cap. No failed job is rewritten into success.
- Later-stage wire input reuses exact citation handles instead of repeating quotes. Full extraction sources are preserved; no input bound is increased.
- Grounding now receives only each candidate's cited sources and statement, omitting prior scope/relationship judgements. Being requested does not mean being signed or accepted. The final one-source diagnostic supports this correction for one verbatim case only.
- When-stage schema enumerates actual source IDs separately from citation handles. Mediation keeps all signed/discussion/coordination sources and cited evidence, omitting only uncited evidence metadata already used during extraction/grounding. Full snapshot/graph and funded protections remain intact. Source IDs and conservative input units are traced per stage. These final when/mediation changes are deterministically tested; **a new full live project run is not yet verified**.

The full project's Free Plan HTTP 413 remains an acceptance blocker: the final stage projection needs an actual bounded live rerun before success can be claimed. No paid-tier workaround is authorized. Human participant decisions, a reviewed real-model proposal and complete negotiation/settlement demonstration remain open. Provider execution in local QA is paused after consuming the allowance; the ACL-protected private configuration is preserved.

## Financial and credential boundaries

All project attempts compared canonical settlement reads before/after. **2,000,000 token units = 1,600,000 paid + 400,000 refunded; outstanding 0**, unchanged. No wallet requests, public broadcasts, proposals or votes were submitted. Existing Aevum contracts, keystores, transaction history and intentionally revoked GitHub grant remain unchanged. Local Anvil integration transactions are synthetic test transactions only.

The initial outbound smoke was rejected by automatic approval review for insufficiently specific data-sharing authorization. No model call occurred then. The owner subsequently explicitly approved the payload/destination before the permitted run. A later approval-review timeout was retried once as permitted and succeeded. An inline Windows quoting preflight failed before reading configuration; the checked `scripts.verify_groq_configuration` module replaced it. No credential was printed or committed.

## Local verification and environment failures

The first expanded full run had **257 passed / 1 failed**, historical-code `RPC_UNAVAILABLE`. [Log](phase4-groq-first-full-failure.txt). A read-only diagnostic confirmed `BlockOutOfRangeError` on the long-running original Anvil: [metadata](phase4-anvil-history-check.json). The following attempt also ended with a Windows native **stack overflow**, not a passing suite: [log](phase4-groq-native-failure.txt).

Test RPC is now configurable through `GUILDFLOW_TEST_RPC_URL`, restricted to HTTP loopback and guarded by chain ID 31337 in the deployer. A separate existing-image Anvil on **8547** preserves the original 8545 chain. The first isolated full checkpoint passed **259 tests**, one warning, 390.66s: [log](phase4-groq-isolated-intermediate.txt). Final source-only grounding/mediation refinements passed **37 targeted tests**, one warning, 24.09s: [log](phase4-python.txt); these overlap full-suite coverage. **Final complete local suite: 261 passed**, one warning, 391.73s, [full output](phase4-full-python.txt). Exact command: `node docs/testing/run-intelligence-tests.cjs --full --stage --isolated-chain`. No skips or counts inferred from partial output. The dedicated QA node was stopped after completion; original local state was preserved.

Fresh Node **69/69** passed in 2.14s; generated artifacts/typecheck, backend Ruff (126 files formatted) and final Docker API/worker builds passed. Runtime v6/disabled-provider/readiness were independently checked: [metadata](phase4-groq-runtime.json). Contracts/ABI/financial policy are unchanged. Existing screenshot fixtures remain fixtures; there is no fabricated screenshot of a successful full live-model project result. Git whitespace check initially flagged trailing spaces in the verbatim pytest failure trace; report-only trailing whitespace was normalized without changing any outcome/error line.

Implementation `1143bfc411acd4fbe0c406486ce88df478d304cc` passed all gates in actual [GitHub Actions run 48337183924](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/48337183924), including Solidity/Node, PostgreSQL migration, Python lint/format/integration, generated artifacts, typecheck/build, npm audit and Playwright. [Exact metadata](phase4-groq-ci.json). This CI proves engineering checks for that SHA; it does not turn the failed real-model runs into successful product acceptance. Subsequent report/metadata commits preserve the implementation.
