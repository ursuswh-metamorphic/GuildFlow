# Phase 4 implementation and verification — 9 December 2026

The research-driven advisory backend and Modern Guild interface are implemented. This report describes the initial pre-provider checkpoint. The subsequent 11-request Groq Free Plan run is documented in [GROQ_LIVE_RESULTS.md](GROQ_LIVE_RESULTS.md): real failures, corrective code and a successful isolated source diagnostic, with **full live project/negotiation acceptance still blocked**. No model-quality result is inferred from deterministic tests or screenshots.

## Research and reuse

| Repository | Inspected commit | Production reuse |
|---|---|---|
| ReqLens | `17630ea3150a86c1183346611564095254d5c346` | No upstream source copied. Independently implemented evidence gating, exact source traceability, typed candidate relations and bounded graph impact traversal. |
| microsoft/ProMediate-Eval | `6b4b857d1304a9f18ef100511d53f9694762f597` | No upstream source copied. Adapted the separation of decide-when/decide-how, productive silence, explicit issue/options and participant decisions. No simulated production humans. |

[Exact paths/symbols, licenses, dependencies, ten ReqLens responsibilities, rejected behaviors and executed upstream metric smokes](../ai/UPSTREAM_RESEARCH_ANALYSIS.md). The isolated smoke executed inspected pure metric bodies rather than upstream initialization or provider calls. ReqLens encoding defects and ProMediate packaging syntax/license metadata discrepancies are documented; full paper reproduction is not claimed. [Raw inspection evidence](../ai/upstream-inspection.json).

## Implemented product and trust boundaries

| Capability | Implementation and limits |
|---|---|
| Authorized project context / minimal temporal graph | `context.py`, `graph.py`: signed agreement/version, roles, tasks, criteria, source metadata, proposals/advisory votes, authenticated discussion and immutable PostgreSQL JSONB snapshots; bounded BFS witnesses. Existing identifiers are reused. Revision changes invalidate snapshots. Complete historical mutable-state reconstruction is deferred. |
| Requirements and scope | `schemas.py`, `policy.py`, `service.py`: strict extraction, separate grounding call, exact source spans, unsupported/contradicted/ambiguous distinctions, explicit uncertainties, scope comparison with signed sources. Model grounding is advisory, not proof. |
| Change impacts | Stored project links and clearly labelled candidate links, direct/indirect witness paths and affected parties; unknown cost/schedule/workload remain null. |
| Mediation | Separate when/how, cooldown, no-intervention outcome, authenticated discussion and explicit option preferences. Silence never becomes approval. No generated votes or participant messages. |
| Human proposal review | Modern Guild side-by-side review, edit/reject/submit through existing proposal validation. Humans select reviewed milestone drafts. Model-authored financial terms and funded shared-scope rewrites are rejected. Existing signatures and activation still apply. |
| Evidence | Stored provenance/hash metadata and local Merkle inclusion validation, including preserved records after revocation. No private snapshot decryption or semantic quality claim. Stored anchor observations do not substitute for current canonical proof verification. |
| Settlement | Canonical read-only claim recommendations, fixed amounts/recipients and deadline/terminal-state checks. No model calldata, wallet, intent, payout or dispute authority. No contract changes or new transactions. |
| Reliability | Existing worker with one bounded advisory lane; immutable terminal jobs, leases, idempotency, user quotas, session/ACL/staleness rechecks, tenant/model/prompt/provider-isolated reuse, redacted usage traces and zero automatic retries. |
| Provider / secrets | Configurable structured-output HTTPS provider; Groq preparation uses GPT-OSS 120B. Known configured credential disclosure/echo is blocked. This is not general semantic injection immunity or arbitrary-secret detection. No model SQL/shell/HTTP/browser tools. |

[Architecture and operational bounds](../ai/ARCHITECTURE.md), [ADR](../architecture/adr/0007-advisory-intelligence-boundaries.md). The model cannot change authority even if malicious content survives semantic reasoning. The owner Agent Security notes informed control/data separation; no formal CaMeL reproduction or AgentDojo benchmark result is claimed.

## Actual commands and outcomes

Windows source is on exFAT. Locked Python/Node dependencies and copied public integration fixtures were staged on NTFS under `%LOCALAPPDATA%\Temp\GuildFlow-phase4-20261209`. The staging scripts exclude credentials, environments and generated caches.

| Command | Actual outcome |
|---|---|
| `node docs/testing/run-intelligence-tests.cjs --full --stage` | **253 passed**, one Starlette/httpx deprecation warning, 380.90s; [complete output](phase4-full-python.txt). PostgreSQL, local Anvil and SMTP integration enabled. |
| `node docs/testing/run-intelligence-tests.cjs` | **29 passed**, one warning, 22.28s; [output](phase4-python.txt). Included in the full count; intelligence provider/registry responses are explicit test doubles. |
| `python -m ruff check app tests scripts migrations` / `python -m ruff format --check app tests scripts migrations` (backend, locked venv) | Passed; 123 files already formatted. |
| `npm run test:contracts` (NTFS stage) | **50 passed**, no failures/skips; Solidity 0.8.30 / Paris / OpenZeppelin 5.4.0; fuzz 256 and invariant runs 128/depth 4096. Existing target-selector warnings remain non-failures. |
| `npm test` (NTFS stage, after contract compilation) | **69 passed**, no failures. |
| `powershell.exe -NoProfile -File docs/testing/phase4-node-check.ps1 -Task check:generated` | Passed OpenAPI/TypeScript, ABI and protocol/golden-vector consistency; contract interfaces unchanged. |
| Same helper with `-Task typecheck`, `build`, `format:check`, `test:design` | Passed; existing Playwright design suite **37 passed** in 33.0s. |
| `docker compose --env-file .env.aevum-runtime --env-file .env.windows-local --env-file .env.local-evidence build api web worker` | Final production images built successfully. Values from private env files were not exported. |
| `node docs/testing/phase4-browser.cjs` | Six final checks passed with actual QA services at localhost:3001; [report](phase4-browser.json). Zero axe violations/page errors/overflow, zero wallet requests/broadcasts/provider calls. |
| `powershell.exe -NoProfile -NonInteractive -File scripts/configure-groq.ps1 -ValidateOnly` | Verified private NTFS directory, protected ACL, current Windows SID and SYSTEM only. No key entry or provider request. |
| `python -m scripts.check_ai_configuration` | No configured credential file or process credential found at last check. Prints presence only. |
| `node docs/testing/phase4-context-preflight.cjs` | Actual authenticated existing-issue context: 17 sources; extract-stage conservative input 16,706 units, below setup limit 24,000. No provider calls, analysis jobs or financial mutations. [Metadata only](phase4-context-preflight.json); later generated-stage sizes remain unknown. |
| `python -m scripts.evaluate_intelligence --help`; `node --check docs/testing/phase4-live-ai-smoke.cjs` | Prepared operator CLI/syntax validation passed; no actual model execution. |

Functional/adversarial coverage includes project ACLs/cross-project references, exact Unicode spans, fabricated/duplicate grounding, prompt-injection authority attempts, forbidden funded/financial changes, stale versions and source updates, revoked sessions, provider-identity changes, credential echo, quotas, immutable snapshots, graph cycles, productive silence, claim deadlines and double-payout exclusion. These are controlled security tests, not a measured real-world attack success rate.

Migration `0009` applied to the retained database and preserves actual prior content digests: 9 agreements, 36 signatures, 15 evidence records/batches/proofs, 74 intents, 15 append-only broadcast observations and 87 chain events. [Before/after evidence](phase4-history.json). Subsequent worker indexing can advance checkpoints normally.

## Browser and visual evidence

Authentication, SMTP challenge, project access, synthetic client discussion and context preview used actual services. Provider-unavailable behavior is actual. Generated analysis/mediation/proposal previews below are **explicitly labelled browser-only render fixtures**, not stored results or model successes. No fixture mutation or financial mutation occurred. Desktop and mobile screenshots were visually inspected; approved fonts, colors and layout conventions are preserved.

| Screen | 1440 | 768 | 390 |
|---|---|---|---|
| Actual discussion / unavailable provider | [PNG](../design/phase4/real-discussion-unavailable-1440.png) | [PNG](../design/phase4/real-discussion-unavailable-768.png) | [PNG](../design/phase4/real-discussion-unavailable-390.png) |
| AI review render fixture | [PNG](../design/phase4/fixture-intelligence-review-1440.png) | [PNG](../design/phase4/fixture-intelligence-review-768.png) | [PNG](../design/phase4/fixture-intelligence-review-390.png) |

QA uses port 3001 because a separate owner project occupies 3000. That project was preserved; original GuildFlow OAuth configuration was not changed. `compose.ai-qa.yaml` exposes only loopback API/web QA endpoints and reuses existing services.

## Failed attempts and corrections

- First Node run: 61 passed / 8 failed because compiled contract artifacts were missing; compiled them, then 69 passed.
- [First full Python attempt](phase4-full-first-failure.txt): 242 passed / 2 failed because G: lacked installed Node dependencies. Switched to the locked NTFS stage.
- [Next staged attempt](phase4-full-stage-failure.txt): 235 passed / 9 failed because tracked public deployment fixtures were omitted. Corrected staging; final full suite passed 253.
- Browser harness waits/selectors initially failed on hidden select options, mobile navigation and duplicate technical text. Corrected test targeting, then reran all six checks against rebuilt images. [Retained earlier page-state capture](phase4-browser-failure.txt) is a failed harness artifact, not a model result.

## Evaluation, CI and remaining owner actions

The 18-case dataset now records the owner's chat approval of agent-drafted labels. It is single-owner review, with no independent adjudicator. **No real Groq output, extraction/scope/impact F1, intervention score, human consensus rate, model latency or billed API cost has been measured.** [Metric-by-metric status](../ai/EVALUATION_RESULTS.md).

Backend slice `4d93dd65eba0c28b5b9642446aacb7c5636ea5eb`: actual [GitHub Actions success](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/48269959680), [metadata](phase4-backend-ci.json). Final UI/provider implementation `d993e5a1b95ab6902b1c8575a663f5af1ba0afbf`: independently observed [CI 48298590031 success](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/48298590031), [full step metadata](phase4-ui-ci.json), including Solidity/Node regressions, migrations, Python checks/integration, generated artifacts, typecheck/build, audit and Playwright. Later reporting/preflight tooling does not alter production code; its syntax and actual no-model context read were checked separately, not counted as another full-suite run.

To unblock actual model work, run `powershell.exe -NoProfile -NoExit -File "G:\GuildFlow\scripts\configure-groq.ps1"` locally and enter the Groq key only in its hidden prompt. Confirm **free quota only** or an explicit spending ceiling. [Full setup](../ai/GROQ_SETUP.md). Planned combined smoke/comparison cap is 11 requests (application at most 4, one-case B0/B1/B2 at most 7), no automatic retry, plan upgrade or paid fallback. Actual account quota can still reject a request. The operator will retain real failures rather than inventing successful reasoning.

After actual analysis, real participants must review options, record their own decisions and explicitly submit a proposal; no automated script will impersonate that approval. Human negotiation, full model evaluation, hosted operations and the separately documented remaining P0 extension-transaction acceptance gates remain open. Existing Aevum receipts are historical evidence, not rerun transactions in Phase 4. No wallet unlock, public broadcast, redeployment, GitHub reauthorization, public publication or hackathon submission occurred.
