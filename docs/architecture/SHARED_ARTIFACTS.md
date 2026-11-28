# Shared schemas, ABI and hash fixtures

Ownership: Pydantic is authoritative for API/protocol DTOs; Solidity is authoritative for ABI; specs 05–07 define commitment encoding. No production financial interface is hand-written in TypeScript.

1. `cd backend; uv run --frozen python -m scripts.export_schemas`
2. From root: `npm run generate:types`
3. `npm run generate:fixtures` uses RFC 8785 canonicalize and OZ StandardMerkleTree 1.0.8; all tree nodes/proofs and algorithm version retained.
4. `npm run test:contracts`, then `npm run generate:abi` from actual Foundry artifacts. Harness and mock ABIs are explicitly test-only. Registry/escrow interfaces are not yet implemented.
5. `npm test`, `cd backend; uv run --frozen pytest` compare frozen Unicode/raw-byte/single/odd-tree/terms vectors independently in JS/Python/Solidity.
6. `npm run check:generated` regenerates every artifact and fails on drift. Change schema/codec, fixtures, ABI, generated types and tests in the same commit.

`packages/shared/fixtures/hash-v1.json` contains synthetic upload records only. tUSD8 amounts 72/63/45 are demo allocations; the token address 0x…0044 is a synthetic encoding fixture, not Aevum config. Local transfer smoke uses MOCK, not official tUSD8.

Future fixtures: agreement manifest and EIP-712 digest/signatures (after D01), source verification, complete API responses, deployment manifest containing chainId, addresses, block, commit and ABI version, reorg/error fixtures and settlement/dispute transcripts. Do not publish customer evidence.
