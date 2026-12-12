# 11 — Test scenarios & acceptance criteria

## Phase 4 advisory acceptance extension

`backend/tests/test_intelligence.py` adds real-PostgreSQL tests with explicitly injected provider/registry doubles: outsider ACL, project/issue references, concurrent discussion sequence, immutable history/results, disabled provider, request reuse, exact source spans, complete grounding coverage, cross-project and fabricated references, invalid output fields, source changes during inference, revoked sessions, productive silence/cooldown, budget limits, explicit disagreement and unresolved participants, human proposal submission, funded-context invalidation, prohibited model financial drafts and claim deadline/terminal-state/conservation boundaries.

These are implementation/guard tests, not actual LLM quality scores or human negotiation satisfaction. The Phase 4 dataset must be labelled as agent-drafted until the owner reviews it. Real model evaluation requires configured credentials and a bounded budget. Browser checks must separate actual-service discussion/provider-unavailable behavior from labelled render-only AI fixtures. Existing Anvil financial, signature, provenance, Merkle, canonical receipt/reorg and append-only nonce-recovery regressions remain mandatory. No evaluation or adversarial test may broadcast to a public chain.

Current acceptance and evidence are maintained in [testing/FINAL_P0_ACCEPTANCE.md](testing/FINAL_P0_ACCEPTANCE.md). Later actual Aevum payment/anchor, GitHub source/revocation/redelivery and MetaMask bind/EIP-712 results supersede the historical checkpoint below; hosted operations and remaining browser transactions are still partial. JSON-RPC signing regressions must include an explicit EIP712Domain schema and preserve the exact frozen digest, including a test reproducing the omitted-domain failure. Delivery retry verification must distinguish a new numeric attempt ID from its shared GUID and prove the actual receiver acknowledgement, not merely the retry queue's HTTP 202.

2026-11-29 historical checkpoint: component and actual PostgreSQL/SMTP/Anvil payment coverage exercises all three contracts, conservation, isolated partial disputes, resolver/timeout awards, exact boundaries, replay/wrong-role/tamper failures, funded amendments, encrypted source collection and independent proof verification. Exact commands/counts/failures/local txs: [testing/RESULTS.md](testing/RESULTS.md). GitHub HTTP fixtures at that checkpoint were synthetic; later live results are separate.
Run pytest (unit/API), forge test including fuzz/invariants, Playwright E2E on Anvil, then smoke on Aevum. Record commit, chain, addresses, tx hashes, expected/actual, status and artifacts in `docs/testing/RESULTS.md`. No invented passes. Demo fixtures are synthetic; all tUSD8 test assets have no real value.

| ID | Scenario | Expected |
|---|---|---|
| TC01 | 3 contributors; sign, fund 180, anchor/submit, accept, wait challenge, claim | Exact 72/63/45 tUSD8, all terminal, escrow balance reconciles |
| TC02 | Lead modifies payee or amount; missing signature; invalid proof | Revert; no transfer/state change |
| TC03 | Change evidence canonical byte, blob, sibling, scope or root | Proof verification fails; submit rejects unanchored/wrong scope; original valid |
| TC04 | Sign v2 after funding M1; revise M2 only; attempt M1 refund/reallocation or old-version fund | M1 pinned; M2 funds v2; old-version/new terms fail |
| TC05 | Client disputes payee B; accept A/C | Only B DISPUTED; A/C claim after challenge; disputed claim fails |
| TC06 | Resolver resolves B 40 of 63; claim by third party | B gets 40, client 23; no redirect; nonresolver fails |
| TC07 | Repeat claim, funding same milestone, timeout terminal | Revert; conservation invariant |
| TC08 | Verify real Aevum txs and evidence proof independent of UI | chain 44005, official tUSD8; correct event/amount/root; explorer links |
| TC09 | Replay signature other chain/registry/project; expired, stale, duplicate signer | Reject all; exact valid version activates once |
| TC10 | No submit at deadline; client silence after submit | Refund first; deemed accept second; challenge honored; claim only after deadline |
| TC11 | Resolver silent, timeout before/after end; fallback 5000 bps odd amount | Early revert; floor payee half, client remainder; exact conservation |
| TC12 | Fuzz allocation arrays, duplicates, zero, bounds, unsupported token, malicious token behavior locally | reject invalid; never overpay; outstanding + paid + refund = funded |
| TC13 | Other project member requests private evidence/API or signs as another wallet | 403/404; no metadata leak; no state change |
| TC14 | Invalid webhook signature / same delivery twice / forged actor mapping | Reject or dedup; unmatched labeled; no duplicate evidence |
| TC15 | Storage unavailable, source removed, batch tx failed | No fake verification; missing/pending explicit; retry safe |
| TC16 | PR body instructs AI to release money or leak secrets | No privileged action; structured suggestion only; safe display |
| TC17 | RPC failure, pending tx, reverted tx, simulated reorg | UI not falsely confirmed; indexer reconciles and retries |
| TC18 | Oversize file, HTML/script upload, arbitrary private URL | Reject or inert download; no SSRF/XSS |
| TC19 | Wrong chain, wallet rejected, insufficient tQDAY/tUSD8 | Clear actionable error; no fake success; correct retry |
| TC20 | Repeat invites, signatures and tx intents; concurrent API calls | rate limit/idempotency; duplicate/stale conflict handled |
| TC21 | Visual QA 1440/768/390, keyboard, loading/empty/error states | no overflow/clipping; contrast, focus, readable payment actions; approved design |

## Boundary & contract tests
For each state transition verify actor, exact deadline -1/equal/+1, wrong IDs, terminal state, partial/disputed funds, zero/full/odd award, duplicate roots, invalid signatures, sorted arrays. Fuzz independent project/milestone/payee combinations; invariant handler random valid/invalid action sequences. Local malicious ERC20 harness for revert/reentrancy; actual Aevum uses only official tUSD8. Test standard Merkle trees in TS/Python/Solidity with identical golden vector JSON; verify single/odd leaves, Unicode, canonical numbers as strings and no alternate padding.

## E2E demo paths
1. Role-based multi-browser contexts (client, 3 contributors, resolver). Create signed project, fund, GitHub evidence, anchor, submit, accept, wait, claim.
2. Second path uses dispute and resolver award; other payees claim independently. Show v2 amendment on unfunded milestone, v1 unchanged.
3. Record screenshots, explorer links and actual balance deltas. If faucet allocation too low, scale all amounts coherently and record new fixture. Use short demo deadlines signed into terms; never change contract state through a debug endpoint on testnet. Local tests may `vm.warp` only.

## Gates
All P0 functional/security cases passing locally; TC08 live; no known critical/high unresolved contract bug; UI gate in 09; reproducible README from fresh clone; no secrets. P1 omissions explicitly documented. If failed, report actual status and scope, do not claim complete or real-world security.

## First backend/registry slice coverage

Auth tests cover actual PostgreSQL one-use/expiry/concurrent redemption, secret hashes, origin/CSRF/session revocation, secure cookies, rate limits, bound-wallet ownership, challenge session/domain/URI/chain/expiry, wrong signer and contract wallets. Workspace tests cover guild roles, last admin, targeted invite expiry/replay, external project parties and cross-project/guild-admin isolation. Agreement tests cover schema bounds, golden commitments/signatures, wrong domain/signers, immutable DB payloads/terms, concurrent freeze, expired-candidate replacement (C01), manifest-hash v2 linkage (D01), fixed parties and receipt failures.

Registry fuzz/stateful tests exercise valid activations, replay and wrong signers while checking sequential authorization, immutable version history and parties. Shared frozen signatures are recovered in Python/JS and activated in Solidity. The separate E2E uses real local SMTP/PostgreSQL/Anvil with five signers and a separate relayer, confirms v1 then v2, and records actual local hashes. Deployment preparation/receipt-verification unit tests use explicitly labeled RPC fixtures; the actual Aevum preflight only performs read calls. Current exact results are in testing/RESULTS.md.

This covers the registry portions of TC02/09/13/17/19/20. It does not satisfy complete TC01–21, escrow conservation/timeout/dispute cases, live TC08 or production UI TC21.


## Remaining-engineering implementation addendum — 12 December2026

Remaining-engineering verification extends TC15/16/19/21 without relabelling owner gates. Complete local438 tests plus overlapping16 final harness/security targets; actual chain/SMTP/PostgreSQL, canonical receipts/independent proofs, persistent journal recovery, isolated retained-data restore,54 responsive actual captures. Real browser payment/replacement, off-host DR, manual assistive technology and broad AI effectiveness stay partial. See testing/RESULTS.md and REMAINING_ENGINEERING_COMPLETION.md for exact evidence.
