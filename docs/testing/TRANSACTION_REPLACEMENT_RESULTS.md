# Transaction replacement recovery — 2026-12-02

## Implemented and locally deployed

Explicit `POST /api/v1/tx-intents/{id}/replacement` recovers an already-public same-nonce speed-up. Original broadcast binding is preserved. Only the original actor with a currently bound fixed-party wallet may recover PENDING/UNKNOWN broadcasts. The old transaction must have no receipt/mined block and no historical confirmation. New hash must match the exact immutable chain, sender, destination, calldata, zero value and original nonce. Superseded hashes, changed payloads/cancellations and unverifiable legacy nonces fail closed. Confirmations still require exact canonical receipt/event/state checks. [ADR 0006](../architecture/adr/0006-transaction-replacement-recovery.md).

Migration 0008 adds append-only nonce/hash/predecessor history, sequential positions, same-intent foreign keys and parent-row-locked nonce guards. Maximum 64 observations per intent. It does not edit existing commitments, intent payloads, expiry or chain events. API schemas and generated TypeScript were regenerated atomically. No contract or ABI change, deployment or public-chain transaction.

The recovery form now honors a supplied speed-up hash. Its review identifies the previous transaction and offers **Verify replacement receipt**, then normal canonical confirmation; history is optional disclosure. It requests no wallet signature or transaction. Modern Guild typography, colors, artwork and layout are preserved.

## Executed verification

| Actual command/scope | Result |
|---|---|
| `node docs/testing/run-replacement-tests.cjs` | **43 passed**, one existing Starlette warning, 102.28s; [log](replacement-python.txt). Real PostgreSQL/API/ACL with explicit RPC doubles |
| `node docs/testing/run-replacement-tests.cjs C:/Users/USER/AppData/Local/Temp/GuildFlow-phase0-20261129 --full` | **224 passed**, one existing warning, 459.61s, **no skips**; [complete log](replacement-full-python.txt). Includes real local SMTP/PostgreSQL/Anvil payment/registry integrations; not Aevum broadcasts |
| `npm test` in pinned NTFS stage | **69 passed**, zero failed/skipped |
| `npm run test:contracts` | **50 passed**, zero failed/skipped; fuzz and four stateful invariants, 8.39s. Expected optional invariant-selector discovery warnings appeared |
| `npm run check:generated`, `npm run typecheck`, `npm run format:check` | PASS after regeneration; OpenAPI, generated types, golden vectors and ABIs current |
| Backend `ruff check .`, `ruff format --check .` | PASS, 109 files formatted |
| `docker compose build api worker migrate web` in NTFS source stage | PASS: production Next build/TypeScript plus backend/worker images |
| Local migration container; `node docs/testing/replacement-runtime.cjs before` / `after` | Actual exit 0 and version 0007→0008; agreements **9→9**, evidence **15→15**, intents **74→74**, chain events **87→87**. [Read-only snapshots](replacement-runtime.json) |
| `node docs/testing/p0-runtime-check.cjs` after local rollout | Web/API/Mailpit/webhook HTTP 200, database/worker/RPC readiness true, **new replacement route present in running OpenAPI**; [report](runtime-recovered-20261202.json) |
| `node docs/testing/replacement-browser.cjs C:/Users/USER/AppData/Local/Temp/GuildFlow-phase0-20261129` | PASS: supplied hash preferred, pending→confirmed, history, nonce mismatch feedback, Escape; 1440/768/390, zero axe/page errors/overflow and **zero wallet calls**. [Report](replacement-browser.json), [desktop](../design/production/replacement-1440.png), [tablet](../design/production/replacement-768.png), [mobile](../design/production/replacement-390.png) |
| `node docs/testing/check-redelivery-db.cjs` after API restart | Actual GitHub retry **3857332418216222720**, HTTP 202 explicit duplicate acknowledgement; one UNMATCHED inbox/attempts=1, evidence=15, zero active project grants unchanged. [Receipt](github-redelivery-verified.json), [counts](github-redelivery-db.json) |

Targeted 43 are included in full 224, not added to it. The browser uses actual local auth, project and confirmed settlement reads, but **intercepted intent/receipt fixtures**; its hashes and confirmation states are not actual blockchain replacement receipts. Three receipt POSTs are intercepted, not sent to the financial API. Screenshots focus the expanded history and were visually inspected at all three widths.

The complete local payment run conserved **300 mock tokens = 257 paid + 43 refunded**, outstanding/escrow zero, with canonical indexer CURRENT and actual local transaction hashes: [Anvil-only report](replacement-local-e2e.json). The harness's `productionUIImplemented:false` field denotes that test's scope, not current product status. It uses mock GitHub HTTP; live GitHub results are reported separately. Existing Aevum's **2 tUSD8 = 1.6 paid + 0.4 refunded** history remains separate and unchanged.

## Adversarial coverage and retained failures

Replacement tests cover wrong sender/target/calldata/value/chain/hash, missing or malformed/overflow nonce, a different nonce, mined/reverted original, unknown replacement, RPC outage, outsider/other party, CSRF, revoked wallet, missing legacy nonce, duplicate current hash, superseded hash, forged event rollback, concurrent speed-ups and database update/delete/nonce/sequence guards. Ordinary broadcast still rejects a different hash; exact current-hash recovery is idempotent and one canonical event is recorded.

Initial targeted run: 42 passed/1 failed because the new assertion expected 403 for a revoked wallet. The existing API deliberately returns **422/WALLET_NOT_BOUND**; corrected the test to assert that precise contract, without changing authorization. Initial generated check detected expected new OpenAPI/type outputs; after regeneration and copying them back, consistency passed. No failed case is relabeled as successful execution.

## Real MetaMask and remaining gates

Owner explicitly confirmed **Connect allowed → Bind this wallet**. Rejection then successful reconnect is **manual owner-reported PASS**, not an independently captured extension trace. [Exact messages and follow-up](metamask-reconnect-20261202.json). No repeat binding/signing is needed.

No actual MetaMask speed-up, payment or insufficient-token transaction is claimed. Manual recovery is implemented; automatic mempool discovery, wallet cancellation classification and replacing historically confirmed/reorged intents are outside this conservative path. Remaining actual browser transaction/balance/recovery, fresh-host demo and hosted/assistive-technology acceptance keep whole P0 PARTIAL. No AI implementation. Previous checkpoint f1d0179 CI completed/success; this implementation's remote CI must be verified on its own pushed commit.

Final remote verification: implementation **1852a57c579a13e3f6e391304b54f588a1d3a486**, [Actions run 46871125895](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/46871125895), **completed/success**. [Actual metadata](replacement-ci.json) confirms every workflow gate passed, including the complete PostgreSQL/SMTP/Anvil Python suite, Solidity/Node/format, generated/types/build, npm audit and design tests. Counts above are from executed local logs, not inferred from CI metadata. Subsequent CI-record changes are documentation/evidence only.
