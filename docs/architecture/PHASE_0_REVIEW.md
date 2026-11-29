# Phase 0 architecture and security review

Reviewed 2026-11-29 (ICT): AGENTS.md and all specifications 01–13, in order after G0.
Baseline repository contained only those 14 documents. No prior code/tests/Git history.

Follow-up, 2026-11-29: the user approved C01/D01. ADR 0001 and specs 04/05/07 now record the accepted rules; their implementation block is lifted. Auth/wallet/workspace/registry code and component/local-integration tests now exist (STATUS.md, testing/RESULTS.md). The original findings below describe the Phase 0 baseline where stated. Production UI approval and actual Aevum transactions remain open.

Evidence/Protected Settlement follow-up: all specifications were reread before the new slice. Scoped anchoring, per-tranche escrow, funded-state amendments, encrypted GitHub evidence and work/proposal APIs are now locally implemented (ADR 0004). No new material financial-policy conflict was found; approved C01/D01 are unchanged. Current limits/results override historical implementation-status notes below: no public Aevum receipts, live GitHub App authorization, production storage acceptance or approved visual direction.

## Decisions within the approved baseline

- Keep FastAPI modular monolith, Next.js/TypeScript, PostgreSQL and Foundry/OZ. No new service architecture, bridge, platform fee, signer service or mainnet.
- Foundation scope: health/readiness, worker heartbeat, infrastructure migration, strict protocol DTOs, JCS + Merkle/ABI compatibility vectors, test-only token/harness, generated artifacts and CI. Domain modules come in vertical slices.
- Keep draft metadata and indexed financial facts separate. No payment API, authentication bypass, signature collection, escrow deployment or financial-state mock is introduced here.
- Standard EVM tooling, not the unpublished QDay SDK. Compiler 0.8.30 / Paris is a conservative **candidate**, validated locally only until an actual Aevum deployment. No claim about Aevum opcode compatibility yet.
- Protocol amounts stay decimal strings until bounded integer conversion; evidence provenance excludes ACCEPTED, which is a separate submission acceptance fact. Hashing never grants source verification or settlement authority.

## Specification conflicts — affected implementation stopped

| ID | Source | Conflict / consequence | Proposed resolution / approval |
|---|---|---|---|
| C01 | 04 agreements table vs 04 Invariants & migration | Unconditional unique `(project_id,version)` prevents archiving a stale candidate then creating another candidate at that version, which the later paragraph explicitly permits. | **Accepted by user**: immutable candidate UUIDs; partial uniqueness for live SIGNING/SUBMITTED candidates and unique ACTIVE/SUPERSEDED project/version. ADR 0001; implemented with DB indexes/triggers and retry/race tests. |

No conflict was found between the financial state machine in 07 and the authority restrictions in 05/06/10. This is a document review, not an independent contract audit.

## Missing details and engineering dependencies

| ID | Item | Required before |
|---|---|---|
| D01 | **Accepted by user**: prior active manifestHash; first zero (ADR 0001). Manifest schema and signDeadline implemented. Funded-snapshot adapter remains future escrow work; current amendments preserve all old terms conservatively. | Resolved for registry/signing |
| D02 | Registry event/view ABI now specified in 07 and generated from Solidity with frozen cross-language signatures. Escrow snapshots/events remain future work. | Escrow integration |
| D03 | Envelope for canonical dispute reason/decision documents, algorithm version and referenced records. | Dispute implementation |
| D04 | Email transport, application origin, session lifetime, GitHub App installation and authorized test repo, storage/scan policy, retention/dispute hold. | Auth/evidence vertical slices |
| D05 | Confirm maximum milestones/records, batch size, queue attempts and payload sizes. Signed review/challenge/resolution maxima already normative; do not alter. | Resource-bound services |
| D06 | Aevum signer, gas/test tokens, real deploy/receipt, opcode support and confirmation/reorg behavior. Read-only RPC is insufficient. | Live G0/G1 |
| D07 | User-selected concept and approved DESIGN.md. | Production UI |

## Security findings and required tests

- **High if omitted:** every business endpoint must check project ACL; guild membership alone grants no evidence access. No such endpoints exist yet. TC13/18/20 remain unimplemented, not passed.
- **High if omitted:** contract snapshot immutability, exact balance delta, bounded resolver, terminal transfer and cross-tranche conservation need stateful fuzz/invariants in the next contract slice. The foundation codec tests do not establish these properties.
- Public RPC truth is a trust assumption. Readiness checks the expected chain and dependency availability, not transaction finality. Indexer needs block hash reconciliation, receipt matching, cursor rewind and freshness before payment routes.
- Source-verified metadata is a server-owned result after HMAC/API/mapping validation; the EvidenceRecord wire DTO alone must never authorize that label.
- Never canonicalize unknown JSON numbers for financial payloads. Validate protocol schema before hash/encode; no floats, unsafe JS Numbers, permissive address normalization or ad hoc Merkle padding.
- Agreement contracts cannot police prose. Enforce pinned funded scope in API/browser and disclose contract enforcement limits, as already stated in 05.
- Local mock tokens are chain-guarded and stored under contracts/test. Anvil is loopback-only with test keys; never configure it as Aevum or use its keys on public chains.
- Foundation containers expose only loopback ports and have explicit local-only credentials. Production secrets, TLS/CSP/session/CSRF and secret management remain future controls, not implemented assurances.

## Next vertical slice

Auth/workspace and registry slice is implemented after C01/D01 approval. Next obtain a public test deployer address and faucet gas, prepare/review an unsigned registry deployment, then verify the actual authorized receipt. Implement escrow state transitions only against 07 and TC01–12 boundary/invariant tests. Production UI waits for visual approval. Additional implementation security decisions are in ADR 0002 (namespace squatting) and ADR 0003 (actual Aevum opcode compatibility).
