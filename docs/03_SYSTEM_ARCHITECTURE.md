# 03 — System architecture
Decision: modular monolith, EVM-first, single chain per project; one codebase, first Aevum 44005. No microservices or bridge. Deploy immutable contracts; per-chain config and ABI adapter. Proposed stack, verify compatible versions and lock dependencies.

Implementation checkpoint 2026-11-29: AgreementRegistry, EvidenceRegistry and MilestoneEscrow are implemented with a FastAPI modular monolith and durable PostgreSQL GitHub delivery worker. Bounded encrypted snapshots live in PostgreSQL for this slice (ADR 0004); optional local S3 remains infrastructure smoke only. Confirmed settlement reads are pinned to one verified block; stored chain_events are append-only API-observed receipt facts, not a complete background indexer. Automatic log backfill/reorg reconciliation below remains an operational gap. Next.js production UI is still gated.

```mermaid
flowchart TD
  U[Next.js web / wallet] --> API[FastAPI modular monolith]
  U --> RPC[Aevum RPC / wallet tx]
  API --> DB[(PostgreSQL)]
  API --> OBJ[(Private S3 / MinIO)]
  GH[GitHub App] --> WH[Webhook inbox]
  WH --> DB
  DB --> JOB[Worker / evidence + indexing]
  JOB --> OBJ
  JOB --> RPC
  API --> AI[LLM structured output optional]
  RPC --> REG[AgreementRegistry]
  RPC --> EV[EvidenceRegistry]
  RPC --> ESC[MilestoneEscrow]
  ESC --> REG
  ESC --> EV
```

## Stack and module interfaces
Next.js + TS + Tailwind + shadcn/ui; TanStack Query; wagmi/viem; FastAPI, Pydantic, SQLAlchemy, Alembic; PostgreSQL; S3/MinIO; initial durable DB-backed worker (Redis/Celery only if necessary); Foundry/Anvil/Solidity/OpenZeppelin; pytest, Playwright, forge tests. Docker Compose for local. Host web/API/worker separately if needed. TLS, secrets env/server vault; no keys in source. Pin versions at setup, no arbitrary dependency upgrades.

| Module | Owns | Exposes |
|---|---|---|
| Auth/workspace | sessions, wallet links, memberships | authenticated user + project access check |
| Projects | tasks, milestone drafts, deliverables | project/assignment read/write |
| Governance | proposals, manifests, signatures | immutable signed version, terms proof |
| Evidence | source records, batch/proofs, storage | canonical record, verified proof, submission root |
| Settlement | tx intents, indexed facts | wallet tx builder, confirmed state |
| Disputes | case, restricted export | case timeline; resolver decision tx builder |
| AI | optional structured drafts/summaries | suggestions only; no signing/tx/tool write |

Backend never holds user signing keys. Optional anchor operator key limited to EvidenceRegistry; manual anchor by project party supported. Backend cannot release or reassign funds. Client/payee/resolver sign own actions via wallet. Contract events are authoritative for funded/accepted/disputed/paid amounts and active versions. DB is authoritative for draft/task metadata; indexed chain facts are a cache, not authority.

## Data flow / failure handling
1. Draft manifest canonicalized and frozen; wallet signs typed data. API verifies, aggregates signatures; any relayer submits activation. Wait for chain confirmation before active UI.
2. Funding tx from client wallet, exact allowance; indexer validates chain + token + contract + event. UI pending until confirmed. No optimistic paid status.
3. Webhook HMAC verified, persisted, deduplicated; worker fetches source via installation token, stores private snapshot and evidence record. Build Merkle root and proofs; anchor; payee submits root for specific tranche on-chain.
4. Client accepts/disputes; resolver only disputed tranche; permissionless claim executes immutable recipient. Indexer reconciles.

Events retain unique `(chain_id, tx_hash, log_index, block_hash)` observations and partial uniqueness of canonical `(chain_id, tx_hash, log_index)`. Phase 3 implements project-scoped bounded backfill, generated event ABIs, canonical receipt/log/block checks, historical checkpoints and retry/restart recovery. Reorgs orphan old observations and replay projections without changing frozen commitments or original confirmations. Missing external manifests are explicit and require exact verified import. Configurable confirmations start at 2, not a finality guarantee. See ADR 0005 and the Phase 3 testing report. UI distinguishes synchronization, unavailable and transaction pending/confirmed/reverted/reorged states.

## Repo contract
```
apps/web/                  # Next.js
backend/app/{auth,workspace,projects,agreements,governance,evidence,settlement,disputes,integrations,ai}/
backend/tests/
contracts/{src,script,test}/
packages/blockchain/{chains,abi,clients}/
packages/shared/           # generated API/schema types, fixtures
infrastructure/
docs/
AGENTS.md
```
Generate TS API types from OpenAPI; ABI from Foundry artifacts. One schema definition per domain, shared test vectors for evidence/hash. ADRs for deviations. Use mock token locally only, official tUSD8 on Aevum. Deploy output JSON includes chainId, addresses, deployment block, commit and ABI version. Never guess gas/EVM target; smoke deploy and verify opcodes/RPC.


## Remaining-engineering implementation addendum — 12 December2026

Selected-content assessment extends the modular monolith with exact-span consent/freshness, optional authenticated execution records and separate human observations. Standalone authenticated SQLite executor custody remains outside API/worker/model; product execution reviews are dry-run only and execute403. See ai/CONTRIBUTION_INTELLIGENCE.md and ai/EXECUTOR_PRODUCT_BOUNDARY.md.
