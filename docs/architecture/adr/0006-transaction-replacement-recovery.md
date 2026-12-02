# ADR 0006 — Recover an already broadcast transaction replacement

Date: 2026-12-02. Status: implemented engineering decision within the requested P0 wallet recovery scope. No contract, signature, payment, dispute or amendment business rule changes.

## Problem

An intent bound to its first transaction hash could not recover a wallet speed-up. The browser recovery form also preferred the stored hash over the owner's supplied replacement hash. Weakening ordinary broadcast binding would risk confusing a different execution or wallet cancellation with the committed action.

## Decision

Keep ordinary `/broadcast` binding unchanged. Add an explicit actor-only, Origin/CSRF-protected `/tx-intents/{id}/replacement` readback operation with `{txHash}`. The actor must remain a fixed project party with its wallet bound. It never signs, broadcasts, chooses fees or creates a new financial intent.

Only PENDING/UNKNOWN intents with an existing broadcast and no historical confirmed block can switch their current hash. Reject if the previous transaction has a receipt or mined block fields. Verify configured deployment identity and require the new public transaction to match the immutable chain, sender, destination, calldata and zero native value. Its nonce must equal the recorded original nonce. Chain ID is mandatory on replacement observations. A native self-transfer cancellation or changed payload is rejected, regardless of nonce.

Migration 0008 adds `tx_broadcasts`: public hash, decimal uint64 nonce, sequential position and predecessor hash. Observations are append-only in PostgreSQL; composite foreign keys, uniqueness and a parent-row-locked nonce/sequence trigger protect history. At most 64 observations per intent bound response/resource growth. Exact current-hash retries are idempotent; superseded hashes cannot be selected again. Existing project/intent locks serialize concurrent recovery calls.

Ordinary confirmation records nonce metadata when provided by RPC. Legacy observations without a nonce still use their original exact receipt verification. Recovery may obtain the nonce from the still-visible original transaction; if neither public original nor durable nonce history is available, fail closed. No historical data is guessed or backfilled in the migration.

After selecting a valid replacement, reuse the existing receipt, confirmation-depth, canonical block, exact scoped event and stored-state checks. A confirmation failure rolls back both pointer and new history. The prepared transaction, recipients, amounts, action and original expiry remain immutable. Recovering an already-public transaction after preparation expiry grants no new signing authority.

## UX and limits

The owner supplies the full hash from the wallet. Review identifies the previous hash, then **Verify replacement receipt** performs readback. History is behind a disclosure. No Approve in wallet action is shown for a supplied hash.

This is manual hash recovery, not automatic mempool discovery or fee replacement. Mined, reverted, historically confirmed/reorged intents and missing original nonce evidence require reconciliation, not hash substitution. Wallet cancellations are not recorded as successful actions. A single configured RPC remains a trust/availability dependency; canonical checks do not prove Aevum finality. No public transaction is sent solely to induce an error.

## Evidence

[Executed tests and rollout](../../testing/TRANSACTION_REPLACEMENT_RESULTS.md) distinguish PostgreSQL/API tests with explicit RPC doubles, browser intent/receipt fixtures against actual local auth/project services, and owner-reported MetaMask connection acceptance. Actual extension speed-up acceptance remains separate.
