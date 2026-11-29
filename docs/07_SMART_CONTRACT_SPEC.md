# 07 — Smart contract specification (normative)
Target Aevum 44005; non-upgradeable Solidity + OpenZeppelin primitives. Pinned Solidity 0.8.30 / Paris / OZ 5.4.0 (ADR 0003). tUSD8 only on testnet; constructor immutable token; 6 decimals verified via RPC. No mainnet, no admin withdrawal, no platform fee, no fee-on-transfer token support. Use custom errors, SafeERC20, ReentrancyGuard, CEI. All amounts uint256 base units. All three contracts below are implemented and locally tested. Actual Aevum deployment, 2 tUSD8 funding/settlement and partial-dispute receipts are verified in testing/AEVUM_LIVE_RESULTS.md; confirmed deployment manifests are under deployments/aevum. Using audited primitives does not constitute an audit of GuildFlow.

## AgreementRegistry
```
struct Agreement { bytes32 projectId; uint256 version; bytes32 prevHash; bytes32 manifestHash; bytes32 termsRoot; bytes32 partiesHash; uint256 signDeadline; }
activate(Agreement a, address client, address[] contributors, address resolver, bytes[] signatures)
activeVersion(bytes32 projectId) -> uint256
getVersion(bytes32 projectId, uint256 version) -> (bytes32 manifestHash, bytes32 termsRoot)
getParties(bytes32 projectId) -> (address client, address[] contributors, address resolver)
isContributor(bytes32 projectId,address account) -> bool
agreementDigest(Agreement a) -> bytes32
deriveProjectId(address client,bytes12 nonce) -> bytes32
```
Validate client/resolver/contributors distinct nonzero, contributors sorted, count 2–5, all EOA signatures (order client, sorted contributors, resolver), partiesHash, EIP-712 domain/expiry, next version, prevHash. For initial activation store parties; later require exactly same partiesHash. No project registration without all signatures. TermsRoot and manifestHash nonzero. Emit AgreementActivated(projectId indexed, version indexed, manifestHash, termsRoot, partiesHash). Registry doesn't judge prose; independently verifiable typed commitments and funding proofs enforce money.

Approved D01 (ADR 0001): prevHash equals the previous active manifestHash, zero for v1. `block.timestamp >= signDeadline` is expired. All state writes follow complete signature validation; any relayer may execute the fully signed activation. Unknown version views return zero hashes; unknown projects return zero/empty parties. Event ABI: `AgreementActivated(bytes32 indexed projectId,uint256 indexed version,bytes32 manifestHash,bytes32 termsRoot,bytes32 partiesHash)`.

Namespace protection (ADR 0002): the first 20 bytes of projectId must equal client; its remaining 12 bytes are a project nonce. `deriveProjectId` exposes that exact encoding. This prevents another client from squatting an ID in the first activation without changing the required activate interface or introducing an administrator. All parties, including the resolver, remain EOA-only; addresses with deployed/delegated code are unsupported.

## EvidenceRegistry
```
anchor(bytes32 projectId, bytes32 milestoneId, address contributor, bytes32 root)
isAnchored(bytes32 projectId, bytes32 milestoneId,address contributor,bytes32 root) -> bool
```
Require existing active project, contributor membership, nonzero milestone/root; caller contributor or configured project anchor operator. MVP operator set once at deployment, immutable, limited to anchor; self-anchor always works. Duplicate root rejected or idempotent no-op (choose no-op). Scope may refer to an unfunded draft milestone; escrow checks exact scope on submit. Emit EvidenceAnchored(projectId indexed,milestoneId indexed,contributor indexed,root,submitter).

Constructor: `EvidenceRegistry(AgreementRegistry registry,address anchorOperator)`; registry must have code. Operator is deployment-wide, with authority limited to roots for that registry's project contributors; zero disables it. No setter or payment authority. `getAnchor(projectId,milestoneId,contributor,root)` returns `{exists,submitter,anchoredAt}`. Duplicate anchors preserve first submitter/time and emit no new event. Scope key is `keccak256(abi.encode(projectId,milestoneId,contributor,root))`.

## MilestoneEscrow
```
struct Terms {
 bytes32 projectId; uint256 version; bytes32 milestoneId; address token;
 uint256 budget; uint64 submissionDeadline; uint32 reviewSeconds;
 uint32 challengeSeconds; uint32 resolutionSeconds;
 address[] payees; uint256[] amounts; uint16[] fallbackPayeeBps;
}
fund(Terms terms, bytes32[] merkleProof)
submit(bytes32 projectId,bytes32 milestoneId,bytes32 root) // msg.sender payee
accept(bytes32 projectId,bytes32 milestoneId,address payee) // client
openDispute(bytes32 projectId,bytes32 milestoneId,address payee,bytes32 reasonHash)
resolve(bytes32 projectId,bytes32 milestoneId,address payee,uint256 awardPayee,bytes32 decisionHash)
claim(bytes32 projectId,bytes32 milestoneId,address payee) // anyone; fixed recipient
applyTimeout(bytes32 projectId,bytes32 milestoneId,address payee) // anyone
getMilestone(projectId,milestoneId) -> milestone snapshot
getTranche(projectId,milestoneId,payee) -> tranche snapshot
```
Terms leaf exactly `keccak256(bytes.concat(keccak256(abi.encode(projectId,version,milestoneId,token,budget,submissionDeadline,reviewSeconds,challengeSeconds,resolutionSeconds,payees,amounts,fallbackPayeeBps))))`. Verify MerkleProof against active version root (05); token matches immutable; only client funds; unique (projectId,milestoneId) across versions; deadline future; durations nonzero and bounded (max review/challenge 30d each, resolution 90d); payees sorted unique subset of contributors, positive amounts sum budget, arrays match, each fallback ≤10000 bps. Fund exact amount using SafeERC20 and balance delta equality. Snapshot all terms and client/resolver/payees. Emit MilestoneFunded + TrancheAllocated for each.

Constructor: `MilestoneEscrow(IERC20 token,AgreementRegistry registry,EvidenceRegistry evidenceRegistry)`; all dependencies require code, token decimals must equal 6, and evidenceRegistry must bind the same registry. `fund` uses the shared `ProtocolCodec.Terms` tuple above; no codec divergence. One to five payees may be a sorted subset of the project's two to five contributors. Incoming transfers check exact escrow delta; outgoing transfers check exact escrow and recipient deltas. A failed second payout/refund leg reverts the first leg, counters and state. Unsolicited tokens remain unallocated with no sweep function.

`getMilestone` field order: `(bool funded,uint256 version,bytes32 termsHash,uint256 budget,uint64 submissionDeadline,uint32 reviewSeconds,uint32 challengeSeconds,uint32 resolutionSeconds,address client,address resolver,address[] payees,uint256 outstanding,uint256 paid,uint256 refunded)`. `getTranche` order: `(uint256 amount,uint16 fallbackPayeeBps,State state,bytes32 submissionRoot,uint256 submittedAt,uint256 acceptedAt,uint256 disputedAt,uint256 awardPayee,bytes32 reasonHash,bytes32 decisionHash,bool fallbackResolution,uint256 paid,uint256 refunded)`. State ABI values are NONE=0, FUNDED=1, SUBMITTED=2, ACCEPTED=3, DISPUTED=4, RESOLVED=5, SETTLED=6, REFUNDED=7. Read `fundedMilestoneCount/At` for enumeration and `totalFunded/Outstanding/Paid/Refunded` for global accounting. Solidity-generated ABI remains authoritative.

## Per-tranche state machine
States: FUNDED, SUBMITTED, ACCEPTED, DISPUTED, RESOLVED, SETTLED, REFUNDED. Terminal SETTLED means some payee award paid; REFUNDED means zero payee award. Store amount, submissionRoot, submittedAt, acceptedAt, disputedAt, awardPayee, decisionHash, paid/refund counters. All transitions operate on one tranche; milestone status derived (all terminal => closed).

| From | Action / actor / predicate | To / effect |
|---|---|---|
| FUNDED | payee submit nonzero anchored root; now < submissionDeadline | SUBMITTED; submittedAt=now |
| FUNDED | anyone timeout now ≥ submissionDeadline | REFUNDED; 100% to client |
| SUBMITTED | client accept before review end | ACCEPTED; acceptedAt=now |
| SUBMITTED | client or payee dispute before review end + challengeSeconds | DISPUTED |
| SUBMITTED | anyone timeout now ≥ review end | ACCEPTED; acceptedAt=review end (deterministic, not caller time); if challenge elapsed, still claim separately |
| ACCEPTED | client or payee dispute now < acceptedAt + challengeSeconds | DISPUTED |
| ACCEPTED | anyone claim now ≥ acceptedAt + challengeSeconds | SETTLED; full amount to payee |
| DISPUTED | resolver resolve before disputedAt + resolutionSeconds, award 0..amount | RESOLVED; store award, decisionHash |
| DISPUTED | anyone timeout at/after resolution end | RESOLVED; award=floor(amount*fallbackBps/10000), client gets remainder; explicit fallback event |
| RESOLVED | anyone claim | SETTLED or REFUNDED; transfer award to payee and remainder to client atomically |

`review end = submittedAt + reviewSeconds`. Dispute allowed in SUBMITTED through review+challenge even if deemed acceptance hasn't been materialized; this is intentional to prevent calling timeout changing challenge eligibility. At exact deadlines use strict `<` before and `>=` after. Claim in SUBMITTED requires first applyTimeout; UI may present two txs. No reset of timers by anyone. No replacement of submission root; supplemental anchors are evidence only. Dispute reason and decision are opaque nonzero hashes of off-chain documents; on-chain timestamps are block times.

Timeout choices: silent client => deemed acceptance after signed review/challenge windows; missed submission => refund; absent resolver => predetermined split agreed before funding. Suggested fallback 50/50 for demo, **not a fairness guarantee**; show exact fallback amounts to all signers. Production needs research on enforceability, appeal and recovery. Demo short windows are signed by everyone (e.g. review 120s, challenge 60s, resolution 180s); UI label demo, do not bypass clocks. Use `vm.warp` only in local tests. No arbitrary admin unlock.

## Events
Exact event signatures (first three scope/actor fields indexed):

```solidity
MilestoneFunded(bytes32 indexed projectId,bytes32 indexed milestoneId,address indexed client,uint256 version,bytes32 termsHash,uint256 budget)
TrancheAllocated(bytes32 indexed projectId,bytes32 indexed milestoneId,address indexed payee,uint256 amount,uint16 fallbackPayeeBps)
EvidenceSubmitted(bytes32 indexed projectId,bytes32 indexed milestoneId,address indexed payee,bytes32 root,uint256 submittedAt)
TrancheAccepted(bytes32 indexed projectId,bytes32 indexed milestoneId,address indexed payee,uint256 acceptedAt,bool deemed)
DisputeOpened(bytes32 indexed projectId,bytes32 indexed milestoneId,address indexed payee,address opener,bytes32 reasonHash,uint256 disputedAt)
DisputeResolved(bytes32 indexed projectId,bytes32 indexed milestoneId,address indexed payee,uint256 awardPayee,bool fallbackResolution,bytes32 decisionHash)
TrancheSettled(bytes32 indexed projectId,bytes32 indexed milestoneId,address indexed payee,uint256 paid,uint256 refunded)
TrancheRefunded(bytes32 indexed projectId,bytes32 indexed milestoneId,address indexed payee,uint256 refunded)
```

Reason and resolver-authored decision hashes are nonzero. Automatic fallback has `fallbackResolution=true` and zero decisionHash because no resolver document exists. Every terminal transfer emits TrancheSettled; zero-award transfers additionally emit TrancheRefunded. Events occur only after successful transfers; reverts are atomic.

## Invariants
I1 sum tranche amounts = funded budget; per milestone sum outstanding + paid + refunded = funded. Global token balance ≥ total outstanding; direct unsolicited tokens not allocated. I2 no payee/client/amount rewrite after fund; new versions cannot affect existing escrow. I3 all actions check role, state, scope, deadlines; resolver has no undisputed authority. I4 terminal cannot transition/transfer again; double payout and double funding blocked. I5 dispute only locks its tranche. I6 signed commitments domain-bound; stale, expired, duplicate, replayed signatures rejected. I7 anchor roots alone never authorize release. I8 all token transfers use exact integer accounting, no rounding loss (refund receives remainder). I9 no backend/AI/admin arbitrary payout, no bridge. I10 reentrancy-safe and failures leave funds/state consistent. Foundry fuzz/invariant tests + local/anvil + actual Aevum smoke. If contract bug discovered, redeploy fresh testnet instance and disclose old one, never silently change addresses.
