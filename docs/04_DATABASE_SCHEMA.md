# 04 — Database schema
PostgreSQL, UUID PKs unless stated; UTC timestamptz; `bytes32` serialized 0x + 64 hex; addresses normalized lowercase for comparison, checksum display. Monetary base units `numeric(78,0)` ≥0, API decimal strings; no float. All tables include created_at where relevant. Migration order: auth → workspace/project → agreements → evidence → settlement/dispute/indexer. Project-scoped authorization on every read/write.

| Table | Fields / constraints |
|---|---|
| users | id, email unique normalized, display_name |
| sessions | id, user_id FK, token_hash, expires_at, revoked_at |
| wallet_links | id, user_id FK, chain_id, address, verified_at, revoked_at; unique active `(chain_id,address)` |
| auth_nonces | id, user_id, nonce_hash, expires_at, used_at; one-use |
| guilds | id, name, created_by |
| guild_members | guild_id, user_id, role admin/member; PK pair |
| invites | id, guild_id, project_id nullable, email, role, token_hash, expires_at, accepted_at |
| projects | id, guild_id, chain_id, chain_project_id bytes32 unique per chain/deployment, name, status DRAFT/ACTIVE/ARCHIVED, lead_user_id, created_by |
| project_parties | project_id, user_id, wallet_address, role CLIENT/CONTRIBUTOR/RESOLVER; unique user and wallet per project; freeze on first activation |
| milestone_drafts | id, project_id, chain_milestone_id bytes32, title, description, revision, budget_units, submission_deadline, review_seconds, challenge_seconds, resolution_seconds; unique `(project_id,chain_milestone_id,revision)` |
| allocation_drafts | milestone_draft_id, payee_user_id, amount_units, fallback_payee_bps; unique pair; sum = budget enforced in service+contract |
| tasks | id, project_id, chain_milestone_id, assignee_id, title, acceptance_criteria, status TODO/IN_PROGRESS/SUBMITTED/ACCEPTED; task status not financial state |
| proposals | id, project_id, base_version, type, change_json, rationale, status DRAFT/OPEN/APPROVED/REJECTED/STALE/APPLIED; APPROVED = indicative |
| votes | proposal_id, voter_id, vote YES/NO/ABSTAIN, updated_at; one per voter |
| agreements | immutable candidate id (UUID), project_id, version, prev_hash, manifest_jcs text, manifest_hash, terms_root, parties_hash, sign_deadline, status SIGNING/SUBMITTED/ACTIVE/SUPERSEDED/STALE; partial uniqueness for live candidates and unique activated project/version pairs; active only from verified chain facts (ADR 0001) |
| agreement_terms | agreement_id, chain_milestone_id, leaf_hash, proof_json, encoded_terms_json; unique pair |
| signatures | agreement_id, signer_address, typed_digest, signature, signed_at; unique pair |
| integrations | id, project_id, provider, installation_id, repository_id, status; encrypted credential ref only |
| webhook_inbox | id, provider, delivery_id, payload_object_key, status, attempts, received_at; unique provider/delivery_id |
| evidence_records | id bytes32, project_id, chain_milestone_id, task_id, contributor_id, source_type, source_id, source_revision, verification_level, canonical_jcs, record_hash, blob_object_key, content_hash, observed_at, supersedes_id nullable; immutable once batched; unique source event identity scoped by project |
| evidence_batches | id, project_id, chain_milestone_id, contributor_wallet, root, status BUILT/PENDING/CONFIRMED/FAILED, tx_hash, created_at; unique `(project_id,chain_milestone_id,contributor_wallet,root)` |
| evidence_proofs | batch_id, evidence_id, leaf_hash, sibling_hashes_json; PK pair |
| indexed_milestones | chain_id, escrow_address, project_id, chain_milestone_id, version, terms_hash, funded_units, funded_tx, block_hash; unique deployment/project/milestone |
| indexed_tranches | indexed_milestone_id, payee_wallet, amount_units, state, submission_root, submitted_at, accepted_at, dispute_at, awarded_payee_units, paid_payee_units, refunded_units; unique milestone/payee |
| disputes | id, indexed_tranche_id, opened_by, reason, status OPEN/RESOLVED/FALLBACK, resolver_wallet, resolution_evidence_root, decision_tx; on-chain authoritative |
| dispute_artifacts | id, dispute_id, evidence_record_id nullable, blob_object_key, digest, uploader_id |
| tx_intents | id, project_id, actor_id, action, chain_id, target, calldata_hash, tx_hash nullable, status, idempotency_key; unique actor/action/idempotency_key |
| chain_events | chain_id, contract_address, tx_hash, log_index, block_number, block_hash, event_name, decoded_json, confirmed, orphaned; unique chain/tx/log |
| indexer_cursors | chain_id, contract_address, last_block, last_block_hash; PK pair |
| audit_events | id, project_id nullable, actor_id, event_type, subject_id, metadata_json, created_at; append-only application log, not blockchain proof |

## Invariants & migration

Implementation mapping (2026-11-29, migration head `0007`): `milestone_drafts` stores immutable JSONB terms/allocation revisions; no separate allocation projection is needed yet. `tasks`, `proposals`, `votes`, `github_identities`, `github_integrations`, `github_oauth_states`, `github_bindings`, `webhook_inbox`, `evidence_records`, `evidence_batches`, `evidence_proofs`, `tx_intents`, `dispute_documents`, and `chain_events` are implemented. GitHub IDs are 64-bit numeric identities. Snapshot/webhook/OAuth-verifier bytes use authenticated AES-GCM ciphertext in private PostgreSQL, not plaintext object keys. No user or installation access token persists. Evidence is immutable from creation, stricter than the baseline once-batched rule.

`chain_events` retains separate block-hash identities with partial uniqueness for canonical chain/tx/log observations; only orphan flags may change. Live verified RPC supplies indexed_milestones/indexed_tranches views. Phase 3 implements chain_sync (durable project cursor/status/retry/canonical version), chain_checkpoints (height/hash with orphan flag), and append-only chain_reorgs (previous checkpoint/common ancestor). Original confirmation facts remain frozen while canonical chain_events supply current projections. Migrations 0006/0007 permit audited canonical regression and preserve party/namespace locks after any historical activation observation, including an external manifest that was never imported. Dispute documents are immutable rationale/reference commitments; authoritative status/awards come from escrow. Allocation, snapshot metadata, proposal body/electorate, transaction payload and frozen project deployment identity have database guards. Webhook payload is immutable while durable attempt/status/backoff fields may advance. Raw retention/erasure and general access-audit storage remain incomplete, not implied by these guards.
DB FK + unique + checks; transactions and row locks for freeze/sign/version races. Never update frozen manifests, evidence canonical payloads or chain event history in place except projection flags; new version/supersession. One signing candidate at a time; failed/stale candidate archived before another uses same version (use partial unique index on non-stale frozen candidates). Restrict source snapshots and exports with project ACL; private objects, short-lived signed URLs. Wallet links prove account control, not legal identity. If a linked wallet is revoked, signed contract wallet remains unchanged (no recovery in MVP). No raw credentials or token approvals in audit logs.

### Approved C01 / D01 clarification (2026-11-29)
Candidate UUIDs are immutable and are never reused. Partial unique indexes enforce one SIGNING/SUBMITTED candidate per project and one live candidate per project/version. A separate partial unique index on `(project_id,version)` for ACTIVE/SUPERSEDED rows enforces one activated candidate for each chain version. Stale candidates retain their frozen bytes and signatures. Expired candidates may be archived and replaced at the same version with a new UUID; expiry is checked against chain block time. `prev_hash` is the preceding active **manifestHash**, or zero for version 1. See ADR 0001.

### First vertical slice storage
Add `login_tokens` (email, token_hash, expiry, used_at), `rate_limits` (hashed bucket key, count, expiry), and session-bound wallet challenges (nonce_hash, message_hash, domain/chain/address/session, expiry, used_at). Only high-entropy secret hashes are persisted. Project drafts may have no chain_project_id until their client is assigned; once allocated it is client-address-prefixed with a random 96-bit suffix (ADR 0002). Projects snapshot deployment registry/escrow/token configuration. Accepted project invites create explicit party access; guild membership by itself grants no private-project access. Frozen agreement payload columns and project-party updates after activation are protected in PostgreSQL, not merely by route conventions.


## Remaining-engineering implementation addendum — 12 December2026

Additive migrations0012–0015: immutable functional_witnesses and witness reviews; immutable execution_reviews with actor/request idempotency; append-only observed preference history; global partial unique authenticated issuer/run identity. No original financial/evidence history is rewritten or reconstructed. Synthetic0015 and original0011 retained backup/history digests verified; generated OpenAPI/types describe exact fields.

## 0017 · Authoritative history

project_activity is a SQL view, never a financial ledger. It excludes orphaned chain events. New logs have observed_at, and old logs remain undated. Agreements and proposals show their current status alongside their creation record. task_revisions and vote_observations use append-only guards. Existing tasks have a single baseline with unknown actor and timestamp. Existing votes provide only their last stored choice. New task edits record the authenticated actor through transaction-local state. The trigger enforces monotonically increasing revisions and fixed task, project and milestone identity. New evidence and linked task discussion store the revision outside signed or hashed payloads. inbox_reads uses (recipient,event_key) as its idempotency key. Invitation tokens and encrypted bytes are excluded from projections.

Upgrade with Alembic before application rollout. Downgrade refuses to discard populated history. A code rollback should retain the schema and suspend old task writers until actor attribution is available. Test restoration separately.
