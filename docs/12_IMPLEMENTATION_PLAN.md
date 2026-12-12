Owner decision — 29 November 2026. Concept C, Modern Guild (assembly), is approved. Root DESIGN.md is the finalized design system. G-DESIGN is closed. Historical exploration instructions below describe the completed selection process. G-UI remains subject to actual frontend validation.

# 12 — Implementation plan | target 29/11–11/12/2026

2026-11-29 current checkpoint: Modern Guild is approved and integrated. G1 is closed by the actual 25-transaction Aevum vertical slice: three verified deployments, all-party activation, three scoped evidence anchors, 2 tUSD8 funding, partial dispute and 1.6 paid/0.4 refunded with zero outstanding. G0/G2/G3/G4 remain subject to their separate conditions; full Phase 3 is partial. P1 stays deferred while remaining P0 GitHub OAuth/source and MetaMask hardening proceed. Canonical indexing is implemented and CURRENT on the real project; public reorgs were not simulated. See testing/AEVUM_LIVE_RESULTS.md. Exact evidence and limits: [STATUS.md](STATUS.md), [testing/RESULTS.md](testing/RESULTS.md).
Deadline 11/12 15:00 ICT. Target internal submission 10/12. Schedule is a planning assumption, not guarantee; solo/agent-assisted. Build one vertical slice early, parallelize design research and core, freeze features by 07/12. No premature microservices.

| Date (ICT) | Workstream | Deliverable / acceptance |
|---|---|---|
| 29/11 | G0 setup + UI research | docs reviewed, register, starter kit check, faucet/RPC smoke, MCP inventory + reference matrix started |
| 30/11 | Foundation + concepts | monorepo, Compose, DB/auth, generated types, chain adapter; 3 concept directions + design review |
| 01/12 | Core contracts & workspace | registry, escrow skeleton, local happy-path tests; project/members/task API |
| 02/12 | Agreements | canonical manifest/terms proof, signatures, activation, funded version pin tests |
| 03/12 | Evidence | GitHub App + import/upload + hash vectors + anchor; independent proof |
| 04/12 | Settlement | per-tranche states, payouts/timeouts, fuzz; UI from approved DESIGN.md |
| 05/12 | First live E2E | Aevum deploy, real tUSD8 fund/claim and explorer receipt; G1 |
| 06/12 | Disputes | freeze, export, resolve/fallback, partial settlement E2E |
| 07/12 | P1 / feature freeze | AI structured suggestions only if P0 complete; optional discussion |
| 08/12 | G2 security + visual QA | TC01–21 review; screenshots, fixes, security findings |
| 09/12 | G3 deployment | hosted demo or Docker, reproducibility, final transaction evidence |
| 10/12 | G4 submission | README, architecture, video, pitch, DoraHacks submission |
| 11/12 | Buffer | verify submission before 15:00 ICT, no late risky feature |

## Task ownership / dependencies
- Agent A contracts: read 05/06/07/10/11; implement registry+escrow+tests and export ABI. Must not change state machine without ADR and updated docs/test vectors.
- Agent B backend: read 03–08/10/11; schema, auth, GitHub, proof generator, API and indexer. Coordinate ABI and shared fixtures with A.
- Agent C design/frontend: first 09 MCP research and 3 concepts, user review gate. Build shell and mock fixture adapter only until approval; then generated API, wallet, states, Playwright. Never invent financial state.
- Integrator: maintain shared types, golden hashes, env/deploy JSON, E2E, security review. One agent can perform roles sequentially; separate branches/worktrees for concurrent edits. No broad conflicting changes.

## Gates
Historical first slice update (before current G1 acceptance): C01/D01 accepted in ADR 0001; auth/wallet, workspace ACL, manifests and registry implemented with local real-service integration. Aevum registry constructor simulation passed read-only with Paris/OZ 5.4.0 (ADR 0003). G1 stayed open then; the current actual Aevum acceptance above closes it. G-DESIGN is now approved as Modern Guild. Exact checks and remaining work: STATUS.md and testing/RESULTS.md.

G0: verify official rules; `eth_chainId=0xABE5`, token code and decimals, faucet; local compose + tests; design inventory. G-DESIGN per 09 before production frontend. G1: vertical slice on Aevum. G2: no unresolved high/critical security defects and visual gate. G3: fresh clone/hosted demo, verified chain state. G4: submission checklist (13). If G1 slips, cut P1 entirely; keep P0 contract controls and evidence, simplify layout/features rather than falsify integrations. Do not skip security review for prize deadline.

## Agent execution order
1. Read AGENTS.md + specs; produce concise plan and blockers. Verify dependencies/docs. Initialize repository (user-approved remote); do not auto-publish secrets.
2. Lock common IDs, ABI and schema; generate fixtures and hash vectors before implementing integrations.
3. Implement small commits with tests and update `docs/STATUS.md`: done, tested, failing, decisions, next action. Run CI for each change.
4. Integrate real wallet and backend with actual chain; no mock production/demo claims. Record exact deployment commit and addresses.
5. Independent review and bugfix loop; document scope changes and residual risks. Do not claim testnet smoke if network unavailable.


## Remaining-engineering implementation addendum — 12 December2026

Remaining-engineering slices are implemented and verified in the required sequence: durable custody, selected evidence/witnesses, disabled executor boundary, isolated governance, frozen benchmark/pilots/security, Modern Guild integration, encrypted recovery and independent clean release. Owner decisions remain separate from implementation. Product signing/public execution stays disabled; original owner runtime0011 is preserved while synthetic release0015 is verified. See REMAINING_ENGINEERING_COMPLETION.md and OWNER_ACTIONS_REQUIRED.md; no entire-P0/production effectiveness claim.
