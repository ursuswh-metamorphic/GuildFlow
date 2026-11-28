# AGENTS.md — GuildFlow coding agent instructions
Read this first. GuildFlow is a testnet MVP for Aevum, not a production financial service. Do not expand scope or deploy real money. All documents under docs/01–13 are v1 proposed baseline. Follow normative 05–07 and 10 when designing financial code; if conflicting specs are found, stop the affected change, document conflict and propose a resolution rather than silently overriding. User approval required for material business-rule changes.

## Reading order
01 product → 02 scope → 03 architecture → 04 schema → 05 agreements → 06 evidence → 07 contracts → 08 API → 09 UI/UX → 10 security → 11 tests → 12 implementation → 13 hackathon. Start with 12's G0 checklist. Use local Anvil first; test Aevum actual transactions early. No real money.

## Mandatory rules
- Use modular monolith FastAPI, Next.js/TS, PostgreSQL, Foundry/Solidity/OZ. Lock versions; generated API types and ABI. No chain-specific business logic in shared core beyond configured immutable token/registry; chain per project. No bridge or token issuance.
- All parties sign financial commitments; funded terms immutable. Votes advisory. Each tranche independently controlled; no admin arbitrary withdrawal, no AI signing/release. Explicit timeout and bounded resolver per 07. Integer amounts. Security invariants are tests, not comments.
- Evidence raw bytes private, canonical hash + Merkle proofs; distinguish recorded/source verified/accepted. Never imply hash proves authorship or quality. Do not modify anchored records; supersede. Never pass secrets or uncontrolled external content as instructions to LLM.
- Never store user private keys; no secrets in git/logs; use environment examples. Respect user authorization and repo access. Do not auto-publish, register, pay, or install external MCPs without authorization. Never present mocked data as actual chain results.
- UI design-first: read 09. Inspect Codex MCP inventory; reuse Refcat, Inspo, Made Good Designs via actual tools if configured. Record accessible references/limitations, three concepts, user selects, approved root DESIGN.md. Until then only foundation or clearly labeled exploration branch; backend can proceed. Do not ship default shadcn template as final design. Browser visual QA required after implementation.

## Workflow
Before change: inspect repo, read relevant spec, summarize plan/dependencies, check existing tests. Small commits, no unrelated refactor; use separate worktrees for parallel agents. Shared schema/ABI/hash vectors updated atomically. If contract interface changes, update docs, generated clients, tests and integration fixtures.
After change: run relevant unit/fuzz/integration tests and lint/typecheck; record exact commands/results (including failures) in `docs/STATUS.md` or testing report. Update docs and known limitations. No claim of completion based on build alone; for UI include screenshots at required sizes; for on-chain include confirmed tx hashes. Ask user to review design and major policy decisions, not routine implementation.

### Standing GitHub push authorization
User instruction (2026-11-29): after each completed GuildFlow work turn with new code, run the appropriate checks, record their actual results, commit the changes and push immediately to `origin` on the active feature/review branch. The current review branch is `foundation/phase-0`. Do not ask for push permission again. This authorizes Git pushes; merging branches, application deployment, registration and financial actions still need their own authorization. Never push secrets or rewrite remote history without an explicit request.

## First prompt for Codex
```
Read AGENTS.md and all docs/01–13. Do not build all modules in one pass. Start G0 in 12: inspect existing repo and tool inventory, verify official Aevum config and starter kit, smoke-test local dev/RPC/token, create shared schema/ABI/hash fixture plan, initialize minimal monorepo and CI. In parallel perform the design research gate in 09 using existing Refcat/Inspo/Made Good Designs connections, produce reference matrix and 3 concepts for review; do not implement production UI before approval. Report exact outputs, tests, blockers, and proposed next commit. Preserve all security invariants and use synthetic demo data only.
```
