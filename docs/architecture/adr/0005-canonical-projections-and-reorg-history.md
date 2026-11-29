# ADR 0005 — Canonical projections and immutable reorg history

Implemented 29 November 2026. Technical reconciliation decision; no financial allocations, signer authority, deadlines or resolver policy changes.

The worker backfills Solidity-generated event ABIs from the immutable registry's first code block, using bounded block ranges and project-scoped topics. It verifies deployment identity, receipt success, exact receipt-log inclusion, block hashes and range-end canonicality before atomically persisting events/checkpoints. Repeated processing is idempotent. RPC failures persist UNAVAILABLE with retry; a checkpoint never advances past rejected data.

On a changed checkpoint hash, find the latest canonical saved ancestor, retain a reorg record, mark old observations/checkpoints orphaned and replay. Original agreement/batch confirmation columns remain immutable. Canonical observations supply current confirmation metadata; historical values remain inspectable. Project active-version regression is allowed only inside an explicit canonical recovery window recorded in chain_sync. Parties and project namespace stay locked forever after any activation observation, including a reorg to version zero.

Migration 0007 also checks immutable event history when no matching local manifest was ever confirmed. Losing the unknown activation to a reorg must not unlock established parties, namespace or deployment identity.

Matching external activations reconcile existing candidates. Unknown manifests produce NEEDS_MANIFEST rather than invented prose. An authenticated import endpoint requires an exact indexed commitment and canonical activation verification. Financial views continue reading verified contract state, independent of cached event history. Existing intent statuses are refreshed; evidence anchors can recover from new canonical observations without rewriting original facts.

Limits: one configured RPC is a trust assumption, confirmation depth is not proven finality, historical RPC code/receipts must remain available, batches have resource quotas, and direct activation verification remains the import path. Reorg adversarial tests use explicit RPC fixtures; actual Anvil backfill/settlement is separately tested. This is not an independent contract audit.
