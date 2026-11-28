# ADR 0003 — Paris bytecode and compatible OpenZeppelin primitives

Status: verified read-only network constraint, 2026-11-29. A real deployment receipt is still required.

OpenZeppelin Contracts 5.6.1 and 5.5.0 pull in a Bytes implementation containing MCOPY when compiling EIP712. Solidity 0.8.30 correctly rejects those imports with the project's Paris target. We did not raise the target to make the build pass.

Actual calls to https://rpc-test.qday.info returned:
- MCOPY creation probe `0x602a6000536001600060015e60016001f3`: JSON-RPC error -32000, `invalid opcode: MCOPY`.
- PUSH0 creation probe `0x602a5f5360015ff3`: result `0x2a`.

These are read-only eth_call executions, not deployed contracts or transactions. They establish that assuming Cancun support would be incorrect for this endpoint today.

Keep Solidity 0.8.30 / Paris and pin OpenZeppelin Contracts 5.4.0, whose cryptography import graph supports that target. Lockfile/audit, signature/adversarial/invariant tests and a full-registry constructor eth_call are required checks. No cryptography primitive is rewritten locally to evade the dependency issue. Compiler/EVM/dependency metadata travels with the prepared deployment; actual Aevum deployment/finality remains unverified until a dedicated test wallet broadcasts and a receipt is confirmed.
