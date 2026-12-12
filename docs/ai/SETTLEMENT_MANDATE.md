# Settlement Mandate — security design for owner review

12 December 2026. **Proposed, not implemented/authorized/enabled.** The model remains advisory and `AgentPolicyBoundary.authorize_execution` denies all execution. No new wallet, signer credential, contract or public transaction is prepared by this document. A testnet-only product is not a production financial service.

The owner's [authorization research](https://app.notion.com/p/42a30da3260781328e8edf9f5b28b7de) and [AP2 authorization framework](https://ap2-protocol.org/ap2/agent_authorization/) distinguish an explicit delegation from proof that a particular action is authorized. GuildFlow would adopt that separation only; it does not implement AP2's credential/mandate formats. [ERC-7710](https://eips.ethereum.org/EIPS/eip-7710) is a delegation interface requiring a delegating contract/manager; the existing GuildFlow contracts do not implement it. No AP2/ERC-7710/7715 compatibility is claimed.

## Narrow first implementation proposed

First authorize a **local-only test prototype**, not public execution: one isolated Anvil 31337, one synthetic project/milestone/tranche, `claim` only, fixed recipients and the contract's existing final award/refund. Maximum funded amount **2 MOCK**, at most one original execution and one explicitly authorized identical-payload replacement, total native fee cap **0.005 local ETH**, expiry **two hours**. No new allowance, approval, funding, evidence acceptance or dispute adjudication. `applyTimeout` needs a separate action scope and boundary tests before being added.

Use a separate gas-only default test identity on that dedicated Anvil, never an owner keystore or production identity. Exact project/manifest/deployment/address and signer public address must be frozen into the concrete mandate during setup. No owner test wallet is substituted. Public Aevum needs a subsequent exact bounded plan and explicit authorization; the existing six keystores are not a gas-only executor grant.

| Bound field | Required verification |
|---|---|
| mandateId, authorizationNonce, idempotencyId | Unique principal-scoped identifiers; durable single-use reservation; reject replay |
| principal / executor | Verified bound project-party principal plus explicit delegation; separately approved gas-only executor public identity |
| project / agreementVersion / manifestHash | Exact canonical registry observation, immutable approved snapshot; no narrative inference |
| chain / escrow / evidence / registry / token | Exact allowlisted deployment and runtime hashes/bindings; local-only first prototype |
| allowedAction / milestone / tranche | One action and exact scope; deterministic selector and ABI encoding, never model calldata |
| beneficiary / client / maximum settlement | Exact funded terms and verified final awards; recipient/amount substitution rejected |
| maxGas / maxFeePerGas / totalFeeBudget | Simulation + bounded estimate and reserved total fees; no unapproved fee increase |
| issuedAt / expiresAt / revokedAt | Current canonical time and live local revocation check before simulation/signing/broadcast |
| originalNonce / originalPayloadHash | Immutable chain/from/to/value/calldata and nonce history; readback recovery only |

## Deterministic control flow

Canonical confirmed state → identity/contract/terms recheck → eligibility → mandate/revocation/expiry → reserve action and gas budget atomically → exact transaction build → simulation → isolated bounded signer → append broadcast observation → existing canonical receipt/event/state verification. A claim sends zero native value to the existing escrow and pays only its fixed contract beneficiaries. The executor holds gas only.

Do not treat time-based eligibility, simulation or pending broadcast as settlement. Explicit states: READY, RESERVED, PENDING, CONFIRMED, REVERTED, UNAVAILABLE, EXPIRED, REVOKED, CONFLICT. An uncertain send reserves nonce/fees and requires readback; it must not trigger another send. RPC outage/stale code/state, changed active agreement, mismatch, exhausted gas or concurrency conflict fails closed.

Revocation is **application enforced** for this executor. It cannot revoke unrelated third parties' permissionless `claim`/`applyTimeout` contract calls. A compromised gas key can bypass off-chain software controls; bound its funded gas balance, isolate signing and monitor/revoke executor access. Contract payout recipient/amount protections remain independently enforced on chain. No admin recovery path is introduced.

## Required tests before any enabled executor

Reject foreign principal/project/chain/contract, stale version/hash, arbitrary selector/value/calldata, recipient/amount changes, expired/revoked mandate, replay, duplicate/concurrent reservation, fee/nonce substitution and simulation failure. Exercise pending, timeout, unavailable RPC, canonical mismatch/reorg, revert and identical-payload replacement recovery. Verify conservation, fixed recipients, terminal-state idempotency and unchanged other tranches on a fresh local chain.

This is an internal design review, not an independent audit. Owner approval of this concrete local-only scope must precede executor implementation/enabling under the current task's gate. Separate explicit signing/broadcast approval is required for Aevum; no real-money/mainnet path is proposed.
