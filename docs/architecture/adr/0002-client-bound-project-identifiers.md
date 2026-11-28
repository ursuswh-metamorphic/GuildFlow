# ADR 0002 — Client-bound project identifier namespace

Status: implementation security decision, 2026-11-29. No financial allocation, signer authority, timeout or resolver rule changes.

## Context
An unconstrained random bytes32 ID plus a permissionless first `activate` lets an attacker submit a completely different client/contributor/resolver set under the same known ID. All attacker signatures can be valid; checking unanimity alone cannot establish ownership of that namespace. This can deny the intended team its first activation by front-running its transaction.

## Decision
Encode `projectId = bytes20(client) || bytes12(random project nonce)`. The registry requires the prefix to match client. The client signature then authorizes use of its own namespace. A different client cannot squat it; a replay of the exact valid activation is harmless execution of the same signed commitment and subsequent copies fail the version check.

This stays within the bytes32 identifier format and existing activate interface. Expose a pure deriveProjectId helper and use the same encoding in Python/TS fixtures. A project draft receives its chain ID when a client is assigned, before freezing. Changes of draft client reset that ID, while pending candidates and activated parties stay locked.

## Consequences
The identifier reveals the client address, which the agreement/chain already reveals; no anonymity was claimed. The 96-bit random suffix is an identifier nonce, not a signing secret. It is never a substitute for any party's signature. Tests cover another client's pre-registration attempt, random suffix derivation and signature mutation/replay. This adds no administrative registration or custody authority.
