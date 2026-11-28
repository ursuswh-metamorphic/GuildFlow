# Aevum AgreementRegistry deployment workflow

Status: read-only constructor preflight verified; **no public deployment or transaction has occurred**. The preparation/recording tools cannot sign or broadcast. Actual signing happens in a dedicated user-controlled test wallet after authorization for the deployment.

Official sources rechecked 2026-11-29: [network](https://wiki.qday.info/Knowledge/reference/chains), [tokens](https://wiki.qday.info/Knowledge/reference/tokens), [faucet](https://faucet.qday.info/en). Use chain **44005**, RPC `https://rpc-test.qday.info`, explorer `https://explorer-test.qday.info`, native gas **tQDAY** (18 decimals). Official **tUSD8** is `0x456569838f1d43009A91ebA4263147Afd7233483` (6 decimals). The canonical config is packages/blockchain/chains/aevum.json.

## Wallet and faucet requirements

- A dedicated testnet EOA deployer under the owner's control. Only its **public address** is needed to prepare and estimate the transaction. Never put a private key, seed phrase, keystore password or login code in chat, Git, shell command arguments, reports or API requests.
- Claim testnet tQDAY from the official faucet in the wallet/browser. The tool estimates gas against the actual deployment and reports the required maximum native units plus current balance; there is no invented fixed faucet amount. It refuses to declare ready if balance is insufficient. Faucet allocation, login/captcha requirements and actual funding are unverified; no claim was made.
- Registry deployment/activation spends gas only, not tUSD8. The later funding slice needs official tUSD8 in the client wallet and gas for the submitting actors; an ERC20 balance does not pay gas.
- Agreement signing requires distinct client, 2–5 contributors and resolver EOAs. The five-party demo uses client + three contributors + resolver. Typed-data signing itself needs no gas; a permissionless relayer may pay activation gas. Never use Anvil or deterministic golden-fixture keys on Aevum.

## 1. Compile and run the read-only preflight

From a clean committed NTFS/Linux checkout with pinned dependencies:

```sh
npm ci
npm run test:contracts
npm run generate:abi
npm run aevum:preflight
```

The script verifies chain, official token code/decimals, opcode probes and full registry-constructor execution using eth_call. Solidity **0.8.30**, target **Paris**, OZ Contracts **5.4.0** are pinned. Aevum returned `invalid opcode: MCOPY` to a direct probe; PUSH0 succeeded. OZ 5.5/5.6 import graphs require MCOPY and cannot be used by raising the target (ADR 0003). The saved preflight runtime hash is a **simulation** hash, not a deployed registry identity or receipt. Immutable constructor values can differ for an actual deployment.

## 2. Prepare an unsigned deployment

```sh
npm run aevum:prepare -- --deployer PUBLIC_0x_ADDRESS --out deployments/aevum/registry-unsigned.json
```

The checkout must be clean and committed. On Windows using the documented NTFS copy, add `--source-root G:/GuildFlow` to inspect the source Git checkout. `--source-commit SHA` exists for an audited CI/staging artifact; the caller is responsible for its correspondence to the compiled bytes. Prefer building directly from the committed checkout for a release.

The output binds source commit, compiler/EVM/OZ, creation-code hash, chain, EOA sender, pending/latest nonce equality, gas estimate plus 20% margin, legacy gas price, balance and expected CREATE address. It contains only public data and unsigned bytecode. If any nonce is pending or tQDAY is insufficient, resolve that condition and prepare again. Reprepare if code, source, account, nonce, fees or network state changes. Do not mistake `transactions: []` for a broadcast result.

## 3. Review and sign locally when deployment is authorized

Review the unsigned transaction in a local wallet that supports contract creation or a locally secured Foundry keystore. Verify chain 44005, deployment with no recipient, value zero, bytecode hash and expected address. Keep the wallet's keys outside this repository. The installed `cast send --help` documents `--create`, `--account`/`--keystore`, `--chain`, `--nonce`, `--gas-limit`, `--gas-price` and `--legacy`; `node scripts/foundry.mjs cast ...` uses the pinned executable and propagates failures. Use an interactive keystore password prompt, never a private-key/password command argument. This guide does not broadcast on the owner's behalf.

Only broadcast the reviewed prepared bytecode from the same account/nonce. A rejected wallet request, failed estimate, reverted receipt or pending hash is not successful deployment. Record the returned actual transaction hash; no example hash is supplied as if it were real.

## 4. Verify and record the actual deployment

After at least the configured confirmation count (currently 2):

```sh
npm run aevum:record -- --prepared deployments/aevum/registry-unsigned.json --tx ACTUAL_0x_TX_HASH --out deployments/aevum/registry.json
```

The verifier checks chain/token, prepared source/artifact, expected address, successful creation receipt, canonical block and confirmation depth, sender/nonce/value/input, nonempty deployed code and EIP-712 name/version/chain/address. The manifest records actual transaction/block/hash/address/runtime-code hash, ABI hash/version, compiler, source commit and explorer link. Tests for this verifier use explicit RPC fixtures; they are not Aevum receipts. The CLI performs only read calls even in record mode.

Configure `GUILDFLOW_REGISTRY_ADDRESS` and `GUILDFLOW_REGISTRY_CODE_HASH` **only from this confirmed manifest**, not the preflight simulation. API projects snapshot configured deployment identity immutably. Registry-only success does not establish escrow, evidence, token transfer, payment readiness or final Aevum confirmation policy.

Commit the public deployment manifest with actual verification results after the authorized operation. Update STATUS/RESULTS and push the review branch. Keep G1 open until the complete intended real Aevum integration is evidenced. No mainnet or real-money use is included.
