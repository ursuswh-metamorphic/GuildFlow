# Shared schemas, ABI and hash fixtures

Ownership: Pydantic is authoritative for API/protocol DTOs; Solidity is authoritative for ABI; specs 05–07 define commitment encoding. No production financial interface is hand-written in TypeScript.

1. `cd backend; uv run --frozen python -m scripts.export_schemas`
2. From root: `npm run generate:types`
3. `npm run generate:fixtures` uses RFC 8785 canonicalize and OZ StandardMerkleTree 1.0.8; all tree nodes/proofs and algorithm version retained.
4. `npm run test:contracts`, then `npm run generate:abi` from actual Foundry artifacts. AgreementRegistry, EvidenceRegistry and MilestoneEscrow ABIs are implemented; harness and mock ABIs are explicitly test-only.
5. `npm test`, `cd backend; uv run --frozen pytest` compare frozen Unicode/raw-byte/single/odd-tree/terms vectors independently in JS/Python/Solidity.
6. `npm run check:generated` regenerates every artifact and fails on drift. Change schema/codec, fixtures, ABI, generated types and tests in the same commit.

`packages/shared/fixtures/hash-v1.json` contains synthetic upload records only. tUSD8 amounts 72/63/45 are demo allocations; the token address 0x…0044 is a synthetic encoding fixture, not Aevum config. Local transfer smoke uses MOCK, not official tUSD8.

`packages/shared/fixtures/agreement-v1.json` is a complete synthetic manifest with three milestones (odd tree), exact canonical bytes/root/proofs/parties hash, domain/digest and five public test signatures. JS/Python/Solidity independently validate it. Its deterministic generator keys are public synthetic fixture material, never public-chain wallets. UUID candidate identity is an off-chain record identifier; the signature binds the manifest commitment, not a mutable database row. ADR 0001 defines prevHash and retry identity; ADR 0002 defines client-prefixed project IDs.

Suite deployment tooling records source commit, compiler/EVM/OZ, creation/ABI hashes, dependency receipts and, only after actual receipt verification, runtime-code hash/block/tx. Local payment E2E records scoped anchors, independent proofs, v1/v2 funded safety, tranche transitions and conserved payouts. GitHub collection uses labeled HTTP fixtures. Aevum suite preflight is eth_call with an empty transactions array and temporary dependency overrides, never a deployment manifest. Do not publish customer evidence.
