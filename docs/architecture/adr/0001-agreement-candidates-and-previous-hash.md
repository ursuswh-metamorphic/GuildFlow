# ADR 0001 — Immutable candidates and manifest-hash version links

Status: **Accepted by the user, 2026-11-29**. Decisions C01 and D01 were explicitly approved before implementation.

## Context
Spec 04 required unconditional project/version uniqueness while also permitting a stale candidate to be replaced at that version. Specs 05/07 named prevHash without identifying which prior commitment it meant.

## Decision
- Each signing attempt has an immutable UUID candidate ID. Its canonical manifest, digest, terms root, parties snapshot, version and deadline never change in place.
- Partial uniqueness applies to live SIGNING/SUBMITTED candidates, including one live candidate per project. ACTIVE/SUPERSEDED rows have a unique project/version pair. Archived STALE attempts remain preserved and do not reserve a chain version forever.
- Replacement of an expired live attempt gets a new candidate UUID. The chain's timestamp is used to establish signature expiry; archiving does not revoke still-valid on-chain signatures.
- `prevHash` is the previous active **manifestHash**, with zero for the first version. Registry and backend enforce the same link, sequential version, domain, parties and expiry. Activation is a confirmed chain fact, never a vote or uploaded transaction hash.

## Consequences / validation
An expired attempt can be retried without overwriting its records. Candidate IDs do not create signature authorization: EIP-712 still binds the actual commitment, chain and registry. DB indexes/triggers, concurrent freeze tests, canonical vectors, EIP-712 negative cases and Solidity replay/version tests validate the decision. Funded escrow terms remain independently pinned; this slice does not implement funding or settlement.
