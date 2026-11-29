# Aevum live integration — 29 November 2026

Owner explicitly authorized testnet-only distribution, deployment and the complete 2 tUSD8 smoke flow using the six existing encrypted keystores. No mainnet use, wallet regeneration or real-money transactions are authorized.

## Actual public-chain result — PASS

All **25 Aevum transactions confirmed**. The owner unlocked the same six existing keystores locally; no wallet was regenerated. All six encrypted-file digests were checked unchanged after the run. The signing process exited and no signing server remains running. Contract source is pinned to commit 17abafc; the password retry improvement is c50d848. Contracts themselves were unchanged between those commits.

| Contract | Actual address | Public transaction |
|---|---|---|
| AgreementRegistry | `0x516d806ef09673c69ad2835a03ff4ef52d8a3735` | [receipt](https://explorer-test.qday.info/tx/0xd70ef083d07aa24b6a9c1a53be4fb7d4f6d9ad9bb900006dce0bea946a7228f8) |
| EvidenceRegistry | `0xd8785373b0176ba990e19f8b4e0e3d29e5b9a5a8` | [receipt](https://explorer-test.qday.info/tx/0xe84ac5dc9fcfc6f593c6b83a8e933ceacd6c82e7948fb6308915edbf6d0a87c2) |
| MilestoneEscrow | `0x63a2adc3eda77d00e7839adfc5af8b52760ffb01` | [receipt](https://explorer-test.qday.info/tx/0x11f292db841440652f56ffbb6605ac90751ca86a3cbd687df8c0918ce453fd95) |

Runtime bytecode, compiler-declared immutable locations, exact creation input and constructor bindings were verified through the original deployment verifier and independently read back afterward. EvidenceRegistry has zero anchor operator; Escrow binds official tUSD8 and the two actual registries. Solidity 0.8.30 / Paris / OZ 5.4.0. This is RPC/build bytecode verification, not a claim of an explorer source-publication badge or independent audit.

The running local API/worker now use chain 44005 and these confirmed deployment identities. A fresh project was created; existing local projects were not repointed. API project ID `7ef0a3c1-6cb9-4920-b920-f957b51b782f`, chain project ID `0xa010c0ec690b94febf22a92e7ef2f49819a9383e71fee247f37833fdd6dbe105`. The real flow passed login, wallet binding, private role invitations, all five EIP-712 signatures, activation, exact 2 tUSD8 approval/funding, three scoped evidence anchors/submissions, two acceptances, partial dispute isolation, resolver decision, payout and refund. Uploads remain **RECORDED**, with no GitHub authorship claim. The real 60-second challenge window elapsed; no public time-warp methods were used.

**2.000000 tUSD8 funded = 1.600000 paid + 0.400000 refunded; outstanding 0, escrow token balance 0, residual Client→Escrow allowance 0.** The lead received 0.8, Contributor 2 received 0.3 from the disputed 0.7 share, Contributor 3 received 0.5, Client received 0.4 refund. Undisputed payouts completed while the other tranche was still DISPUTED.

| Actual step | Explorer |
|---|---|
| ACTIVATE | [actual transaction](https://explorer-test.qday.info/tx/0x20e32391f1341e77ed6d893469bd238eee9c4c11465aab2c84ff8cd908e17176) |
| FUND | [actual transaction](https://explorer-test.qday.info/tx/0x5c27478d97698a428f5a6cd1d32cd978f2220bfe26e70d4ba02b8b2658a3a38a) |
| DISPUTE | [actual transaction](https://explorer-test.qday.info/tx/0x53ab187f32b5fadc78d6b8184c7d69e6e7ea371c03da6d3dd7471a7374376544) |
| RESOLVE | [actual transaction](https://explorer-test.qday.info/tx/0xf2f7b61e0cd9731413ccff9ac9f2c37770996b95ef00b9b51ae3a8e326f5085e) |
| CLAIM_contributor-2 | [actual transaction](https://explorer-test.qday.info/tx/0x6790d4650333cd7f0c8ac997ed490adcc7e95e8d78ab9bb04f56b90de1b04c6c) |

[All 25 receipts and immutable request data](aevum-live.json). `node scripts/verify-aevum-live.mjs` passed independent public readback: successful canonical receipts, transaction fields/fees, bytecode/dependencies, JCS manifest and terms root, active version, three Merkle/anchor proofs, exact role token balances and native/token conservation. [Independent result](aevum-independent-verification.json). That verifier sends zero transactions.

| Cost group | Conservative estimate tQDAY | Actual fee tQDAY |
|---|---:|---:|
| distribution | 0.000375802 | 0.000167383 |
| deployment | 0.010461254 | 0.00436832 |
| scenario | 0.005954812 | 0.002471882 |
| Total | 0.016791868 | **0.007007585** |

Across the six wallets, **1 tQDAY = 0.007007585 fees + 0.992992415 remaining native balances**. All **5 tUSD8 remain accounted for** in these role balances:

| Role | Final tUSD8 | Final tQDAY |
|---|---:|---:|
| deployer | 3 | 0.895095301 |
| client | 0.4 | 0.019087473 |
| contributor-1-lead | 0.8 | 0.019629037 |
| contributor-2 | 0.3 | 0.019606852 |
| contributor-3 | 0.5 | 0.019663237 |
| resolver | 0 | 0.019910515 |

[Fresh wallet readback](aevum-wallet-balances.json); [initial 1/5 faucet balance snapshot](aevum-wallet-balances-before-run.json). The indexer reached CURRENT at confirmed block 4436051, version 1, no missing manifests and no observed reorg. This does not claim an actual public reorg test.

`node docs/testing/aevum-browser-read.cjs` passed real authenticated client/resolver screens against actual Aevum state at 1440/768/390: six screenshots, zero page errors, zero horizontal overflow and zero automated axe violations. [Browser report](aevum-browser-read.json). Client mobile and resolver desktop screenshots were visually inspected; approved Modern Guild identity remains unchanged. No MetaMask injection or browser-wallet signing occurred. [CI on c50d848](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/46271447953) completed successfully; the superseded 17abafc run was cancelled by branch concurrency, not counted as a pass.

G1 (actual Aevum vertical slice) is closed. Full Phase 3 remains partial: live GitHub contributor OAuth/authorized source collection and real MetaMask failure/replacement UX remain pending. Hosted TLS/SMTP, fresh-clone acceptance and hackathon registration/submission are not established by this run. Single-RPC trust and two-confirmation limits remain. P1 has not started.

Live adversarial checks used an actual public `eth_call` revert for activation replay and actual API 403/409 refusals for unauthorized resolution, excessive award, locked disputed claim and double payout. No deliberately failing public transaction was mined or represented with an invented receipt. Separate contract fuzz/invariant tests and CI cover contract-level attacks. A noninteractive rerun of the completed operator returned without unlocking or sending anything; its public journal hash was unchanged.

## Verified before signing

- Actual canonical faucet receipts at block 4433663 transferred 1 tQDAY and 5,000,000 base units of official six-decimal tUSD8 to the dedicated deployer. Both receipts succeeded, their blocks matched the canonical RPC and the token Transfer recipient/amount matched exactly. [Receipts and explorer links](aevum-faucet-receipts.json).
- Actual balance check at block 4433977: deployer 1 tQDAY / 5 tUSD8, nonce zero; the other five wallets zero. [Initial balances](aevum-wallet-balances-before-run.json). Official chain 44005 and [token configuration](https://wiki.qday.info/Knowledge/reference/tokens) were rechecked.
- `python -m scripts.aevum_operator --local` passed the complete real local HTTP/API/SMTP/Anvil rehearsal: 26 transactions, consisting of one local mock-token fixture and the 25 planned integration transactions. Three independent JS evidence verifications passed. **2 mock tokens = 1.6 paid + 0.4 refunded; outstanding and escrow token balance zero.** Partial dispute isolation, all-party signing, replay rejection, bounded resolver award and double-payout rejection were checked. [Journal](aevum-local-rehearsal.json), [console](aevum-local-rehearsal.txt), three `local-proof-*.json` files. These are explicitly local receipts, not public Aevum transactions.
- `pytest -q tests/test_aevum_operator.py`: **15 passed**, one existing Starlette/httpx warning. Checks cover immutable runtime matching, wrong-chain/cheat-method refusal, per-transaction and aggregate fee limits, insufficient balances, durable hash-before-broadcast, ambiguous-submission recovery, reorg rejection and malicious API calldata substitution. A synthetic Foundry-shaped V3/scrypt fixture without an address field additionally verifies correct-password unlock, wrong-password MAC refusal, public-address mismatch and unchanged file bytes. [Output](aevum-operator-tests.txt). Ruff passed; parameterized Compose configuration passed.
- First local rehearsal stopped at the expected activation replay revert because `python -m` and an imported exception class had different module identities. Canonical module entry fixed this before any public signing. [First attempt](aevum-local-first-attempt.json). It is not counted as a passing run.

## Measured gas plan

The full local rehearsal supplies actual gas limits. The estimate below doubles those already 20%-buffered limits, priced at the fresh Aevum quote of 1 gwei at block 4435106. It is an estimate, not an Aevum receipt; every actual transaction is estimated again before signing.

| Category | Conservative gas units | Estimated tQDAY fee |
|---|---:|---:|
| Distribution: five native transfers + one token transfer | 375,802 | 0.000375802 |
| Three contract deployments | 10,461,254 | 0.010461254 |
| Complete agreement/evidence/payment/dispute scenario | 5,954,812 | 0.005954812 |
| Total | 16,791,868 | **0.016791868** |

Transfer 0.02 tQDAY to each of client/three contributors/resolver (0.1 total), reserving 0.9 in the deployer before its fees. Transfer exactly 2 tUSD8 to Client, leaving 3 tUSD8 in Deployer. Enforced aggregate fee cap is **0.05 tQDAY**, maximum gas price 5 gwei; cap or insufficient balance stops signing. [Per-role/category estimate](aevum-gas-plan.json).

## Owner-console operator and current gate

The dedicated CLI is separate from FastAPI/worker. Keys unlock in the owner's local process memory only; passwords use native hidden input, never arguments, environment, reports or files. The helper verifies NTFS ACLs and existing public addresses. It exposes no signing server, accepts no arbitrary remote transaction request and never exports keys. Compiled source hashes, dependency lock, Solidity 0.8.30 and Paris metadata are checked before unlock.

The fixed scenario independently rebuilds each activation/approval/funding/anchor/submission/acceptance/dispute/resolution/claim calldata before signing. Public mode is fixed to the official Aevum RPC, chain 44005 and official tUSD8. A durable public journal records the signed transaction hash before broadcast. Confirmation binds sender, nonce, recipient, input, value, gas/fees and canonical successful receipts. Sequential deployment verification also uses the existing independent Node verifier for bytecode and constructor bindings. Existing projects keep their immutable deployments; the smoke creates a fresh project.

Owner launches through Win+R because prior agent-launched consoles were not visible on the desktop:

```text
powershell.exe -NoProfile -NoExit -File "G:\GuildFlow\scripts\run-aevum-integration.ps1"
```

Enter the existing encryption passwords at six hidden prompts. No passwords belong in chat. The authorized CLI then distributes, deploys, configures only local API/worker, signs all five fixed test parties, anchors RECORDED synthetic uploads, funds 2 tUSD8, accepts two shares, isolates the third dispute, observes the real 60-second challenge window, pays the two undisputed shares, resolves the disputed 0.7 share as 0.3 paid/0.4 refunded, claims and checks conservation. All role EOAs are owner-controlled test fixtures, not independent real users.

Historical first unlock attempt stopped with EthKeyfileValueError before any transaction; the initial zero-transaction journal is preserved in commit c50d848. V3/scrypt compatibility and address-less files were confirmed; the diagnostic/retry fix passed 15 tests. Owner retry then unlocked all six and completed the actual public flow above. No passwords or wallet contents were captured in reports. No additional unlock or faucet action is required for this completed run.
