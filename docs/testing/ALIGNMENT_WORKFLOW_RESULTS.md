# Versioned metadata assessment — 12 December 2026

## Implemented scope

Migration 0011 adds durable, project/session-scoped metadata assessment jobs. An authenticated user selects one active signed milestone criterion and up to eight unique evidence records, reviews the exact destination/model and outgoing summary/hash/source metadata, then explicitly consents to that fingerprint. No private snapshot, diff or test-report bytes are sent or stored in the job. Local canonical/snapshot verification is required before selection. GitHub is never fetched/reconnected.

Existing Origin/CSRF/rate limits apply. UUID idempotency keys bind exact selection/fingerprint; a changed replay fails. Metadata and full-project analyses share the existing per-user daily job count, including failed/cancelled reservations. The worker takes one lease with row locking, makes at most one provider request, checks session/ACL/provider/context after pacing and after generation, and never retries a crashed/failed job. Requester cancellation only works while QUEUED; running disclosure cannot be recalled. Selection/identity/version/provider and terminal observations cannot be updated or deleted. History reports CURRENT/STALE/UNAVAILABLE/INCOMPLETE independently of historical status.

Findings reuse the strict five-label adapter and exact version/criterion/source/citation gates. Modern Guild presents metadata selection, readable disclosure, explicit consent, optional technical payload, state/error/uncertainty/missing/conflicting source spans and separate human review. Functional verification stays NOT_ASSESSED; human acceptance stays in settlement. No financial/governance route, signing tool or payout authority is added.

## Actual checks

| Command / executed environment | Result |
|---|---|
| Locked Python `-m pytest tests/test_alignment_workflow.py tests/test_evidence_alignment.py -q`, real PostgreSQL disposable schemas, registry/model doubles explicitly injected | Initial **19 passed**, one warning, 34.78s; before adding the concurrency case/typed disclosure fields |
| Locked Python `-m pytest tests/test_alignment_workflow.py -q`, final direct-source PostgreSQL target | **10 passed**, one existing warning, 32.36s; covers reviewed consent, idempotency conflict, immutable input/terminal rows, shared quota, foreign records/ACL, cancellation, context/model/version/session revocation, lease expiry, invalid output, mid-call staleness and four-worker concurrency. Overlaps full-suite tests |
| `node docs/testing/run-intelligence-tests.cjs --full --stage --isolated-chain`, old isolated Anvil 8547 | **380 passed, 1 failed, 1 skipped**, warning 1, 563.88s. Payment completed/conserved and independent proof verifier passed, but historical registry-bytecode discovery failed read-only RPC_UNAVAILABLE at block 0x109d. Direct retry returned RPC error -32602; message classification indicates state/block availability, exact pruning cause not proven. [Preserved output](alignment-full-first-failure.txt), trailing whitespace normalized only |
| Same complete run, `GUILDFLOW_TEST_RPC_URL=http://127.0.0.1:8548`, new isolated regression Anvil | **381 passed, 1 intentionally skipped**, one existing warning, 561.58s. Original Anvil/Aevum/executor chain and old regression node preserved. [Actual final output](phase4-full-python.txt). Final trace-budget retention tweak is additionally covered by the 10 direct-source tests; exact final CI still required |
| Generated schema/types, `check:generated`, TS and production Docker backend/web builds | Passed; source/ABI/golden hashing unchanged |
| Ruff check/format | Passed, 164 files |
| Existing `test:design` suite | **37 passed**, 41.0s; historical design/concept cases, not new authenticated assessment runs |
| `node docs/testing/alignment-browser.cjs` against actual retained QA API/SMTP/PostgreSQL and Chrome | Three authenticated component screenshots at 1440/768/390, zero axe/page errors/overflow; exact preview POST only, no model/job/financial/wallet request. Selection change clears consent; disabled provider blocks submission. [Report](alignment-browser.json), [screens](../design/product/) |
| Migration 0011 / original-history readback | All eight table digests unchanged: 9 agreements, 36 signatures, 15 evidence/batches/proofs each, 74 intents, 15 broadcasts, 87 indexed events. All 15 original encrypted snapshots verified with the existing key, zero raw bytes exported; no new assessment jobs exist in QA |

The local positive executor test remains intentionally skipped because its owner-authorized original claim was consumed separately; no second owner-side claim is authorized or attempted. Fresh CI uses its own disposable executor fixture and must be checked at the exact implementation revision. The old `50a849e` and report-only `9cde225` CI passes are prior checkpoints, not a pass for this new slice.

## Observed failures and fixes

- QA initially lacked the existing evidence encryption key because explicit Compose `--env-file` replaced implicit root-env loading. It failed closed: no snapshots selectable, zero provider calls. Runtime helper now reads **only the old key** from ignored `.env.local-evidence` into the process environment, restores the prior environment afterward, and does not import Anvil chain overrides. No key was generated, rotated, printed or committed. An initial overly narrow URL-base64 format check failed; corrected to GuildFlow's existing standard-base64 format for 32-byte AES keys.
- An immediate post-restart login returned503; browser harness now waits for actual API/worker readiness. The criterion label originally included option text; an explicit `htmlFor`/`useId` association fixed exact accessible naming. Screenshot inspection found dense inline choices; reused the existing `.check` spacing and a full-width review panel, then repeated visual/axe checks. [Failures](alignment-browser-failures.json).
- The old disposable Anvil did not serve a historical bytecode read. No contract/indexer check was weakened; the rerun uses a new loopback chain and disposable schemas. Test helper accepts an explicit override still rejected by conftest unless HTTP loopback.

## Actual model and acceptance boundary

**Zero live model calls and zero submitted assessment jobs for this feature so far.** API tests use injected model doubles; actual browser checks only previewed data. One precisely selected metadata disclosure is [prepared for owner review](../ai/METADATA_ASSESSMENT_REVIEW.md), including the recorded summary not explicitly covered by earlier metadata consent. Provider remains disabled pending that decision. Earlier actual standalone synthetic align experiments remain separate observations, not persisted-feature acceptance.

The feature does not claim rich private-source semantics or functional correctness from a summary. Raw-source disclosure, functional witnesses, representative human-labelled held-out evaluation and actual wallet payment/replacement remain separate gates. No favourable model finding, new grant, vote, signature, funding or public transaction is implied.

Research before the new review UI: actual Refcat returned locked Remote “Verifying an identity” / “Review details, Sign” metadata, captured 17 December 2025; no image was accessible/inspected. [UI by Made Good Designs](https://madegooddesigns.com/inspiration/ui/payroll-pay-run-web-minimal-815ec07cc18d) supplied pay-run review/approval metadata. Existing Modern Guild tokens/artwork remain authoritative; no reference code/art/fonts/colors were copied.
