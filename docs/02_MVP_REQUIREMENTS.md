# 02 — MVP requirements
Scope: Aevum Testnet only, tUSD8 only. All identifiers and state semantics follow 04–08. P0 is required for submission; P1 only after P0 E2E; P2 excluded.

| ID | Priority | Requirement / acceptance |
|---|---|---|
| FR01 | P0 | Email login + wallet binding; guild creation, invite; one account can join multiple guilds; project roles immutable after signing |
| FR02 | P0 | Projects, milestones, tasks, assignment, acceptance criteria; draft payment allocations and dates; client invited with explicit access |
| FR03 | P0 | Create immutable agreement manifest, preview, EIP-712 signatures from all project parties, activate on-chain; readable version timeline |
| FR04 | P0 | Scope proposal, comments, nonbinding vote, signature collection; prospective-only amendments; funded terms unchanged |
| FR05 | P0 | GitHub App read-only connection and webhook collector; evidence upload with provenance labels; task/contributor link; manual mapping if uncertain |
| FR06 | P0 | Commit evidence batch root, retain proof and canonical record; independently verify inclusion and show transaction link |
| FR07 | P0 | Client funds milestone with real tUSD8; verify receipt and chain state; display allocations and available escrow |
| FR08 | P0 | Payee submits anchored evidence; client accepts; challenge window; claim to fixed payee; permissionless execution cannot change recipient |
| FR09 | P0 | Client or payee disputes own tranche; other tranches unaffected; resolver decision or signed timeout policy; export evidence bundle |
| FR10 | P0 | Responsive, polished UI, wallet errors, empty/loading/error states, explorer verification; visual QA per 09 |
| FR11 | P1 | AI extracts proposed scope/terms from text and evidence summary with citations; never changes state without explicit user action |
| FR12 | P1 | Project discussion thread, basic notifications; no full realtime chat platform required |
| FR13 | P2 | Figma/Discord/Telegram/email integrations, cross-chain, gas sponsorship, fiat on/off-ramp, commercial arbitration, payment fees |

## Actors
Guild admin invites/manages off-chain workspace; project lead is contributor/coordinator, not privileged treasury owner. Contributor owns allocated tranche; client funds and reviews; resolver has narrowly scoped disputed-tranche power. Non-project guild members do not get private project access. Project parties = client + 2–5 contributors (lead included), distinct wallets; resolver separate. MVP one client, one resolver, one token, fixed parties, one tranche per contributor per milestone (zero allocations omitted).

## Demo contract
Synthetic AI chatbot project, 3 contributors, 300 tUSD8 total (120/105/75). Scale only if faucet permits; use integer token base units. Milestone 1 = 180 (72/63/45); milestone 2 = 120 (48/42/30). M1 funded, M2 draft. Change request adds a new milestone or revises only unfunded M2 via version 2. M1 stays on v1. Submit evidence from a demo repo; one contributor disputed, others approved and claim. Resolve and claim/refund remainder. Show explorer and balances. All test tokens have no economic value. Do not stage synthetic activity as real users.

## Non-goals
No marketplace, time tracking surveillance, AI fairness score, autonomous AI payment, public raw evidence, DAO/token launch, bridge, upgradeable escrow, real-money production. No claim of legal enforceability or guaranteed fairness. MVP accepts manual wallet switching for demo. Do not sacrifice evidence/dispute/payment invariants for a dashboard.

Definition of done: all P0 tests in 11 pass; confirmed Aevum transactions and independent proof verification; UI design gate and documented limitations. If deadline pressure, remove P1 first, not security checks. See 12 for gates.
