# Aevum contract suite deployment workflow

Current: actual Aevum deployment and complete payment/dispute smoke **PASS**, with 25 public receipts and independent conservation readback. See [actual run report](../testing/AEVUM_LIVE_RESULTS.md) and deployments/aevum confirmed manifests. The completed operator journal is idempotent: rerunning it requests no unlock or new transaction. The preparation/recording tools cannot sign or broadcast. Actual signing happens in a dedicated user-controlled test wallet after authorization for the deployment.

Official sources rechecked 2026-11-29: [network](https://wiki.qday.info/Knowledge/reference/chains), [tokens](https://wiki.qday.info/Knowledge/reference/tokens), [faucet](https://faucet.qday.info/en). Use chain **44005**, RPC `https://rpc-test.qday.info`, explorer `https://explorer-test.qday.info`, native gas **tQDAY** (18 decimals). Official **tUSD8** is `0x456569838f1d43009A91ebA4263147Afd7233483` (6 decimals). The canonical config is packages/blockchain/chains/aevum.json.

## Wallet and faucet requirements

- A dedicated testnet EOA deployer under the owner's control. Only its **public address** is needed to prepare and estimate the transaction. Never put a private key, seed phrase, keystore password or login code in chat, Git, shell command arguments, reports or API requests.
- Claim testnet tQDAY from the official faucet in the wallet/browser. The tool estimates gas against the actual deployment and reports the required maximum native units plus current balance; there is no invented fixed faucet amount. It refuses to declare ready if balance is insufficient. The owner obtained 1 tQDAY and 5 tUSD8 via Discord; actual funding receipts and current six-wallet balances are verified in the live report. No additional faucet claim is needed for the completed smoke.
- Contract deployment/activation spends gas only, not tUSD8. Funding needs official tUSD8 in the client wallet and tQDAY for submitting actors; an ERC20 balance does not pay gas. Owner faucet receipts are verified; preparation tools never claim on the owner's behalf.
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

## Full Evidence/Protected Settlement suite

The registry-only commands above remain supported. The suite tool uses the same pinned compiler/target/OZ, official token, nonce/balance guards and read-only receipt validation. Actual 2026-11-29 constructor preflight passed for all three components:

```sh
npm run aevum:suite -- preflight
```

The report is docs/testing/aevum-suite-preflight.json. Registry and EvidenceRegistry runtime dependencies are injected only into the eth_call state override at temporary addresses. They are **not deployed**. Its runtime hashes must never configure real API identities. `transactions: []` and `transactionsSent: 0` are intentional.

Prepare and record sequentially; each subsequent step needs the actual confirmed predecessor manifest, not an unsigned/preflight file:

```sh
npm run aevum:suite -- prepare --contract AgreementRegistry --deployer PUBLIC_ADDRESS --out deployments/aevum/registry-unsigned.json
# Owner reviews and broadcasts the unsigned creation locally when authorized.
npm run aevum:suite -- record --prepared deployments/aevum/registry-unsigned.json --tx ACTUAL_REGISTRY_TX --out deployments/aevum/registry.json

npm run aevum:suite -- prepare --contract EvidenceRegistry --deployer PUBLIC_ADDRESS --registry-manifest deployments/aevum/registry.json --out deployments/aevum/evidence-unsigned.json
# Owner broadcasts; zero anchor operator is the default, so contributors self-anchor.
npm run aevum:suite -- record --prepared deployments/aevum/evidence-unsigned.json --tx ACTUAL_EVIDENCE_TX --out deployments/aevum/evidence.json

npm run aevum:suite -- prepare --contract MilestoneEscrow --deployer PUBLIC_ADDRESS --registry-manifest deployments/aevum/registry.json --evidence-manifest deployments/aevum/evidence.json --out deployments/aevum/escrow-unsigned.json
# Owner broadcasts.
npm run aevum:suite -- record --prepared deployments/aevum/escrow-unsigned.json --tx ACTUAL_ESCROW_TX --out deployments/aevum/escrow.json
```

All PUBLIC_ADDRESS/ACTUAL_* values above are placeholders, never observed addresses/hashes. Supply `--source-root G:/GuildFlow` when using a matching NTFS build of a clean committed source checkout. Dependency verification binds canonical creation receipts, exact compiled creation input/runtime (normalizing only compiler-declared immutable slots), code hashes, confirmation depth and constructor relationships. Escrow always receives official six-decimal tUSD8. An explicit nonzero `--operator` on EvidenceRegistry is immutable and authorizes anchoring only; no operator should be introduced without reviewing that public deployment choice.

After all actual records verify, configure registry, evidence and escrow addresses **and runtime hashes**, token, RPC and chain from those manifests. Create fresh API projects with immutable deployment identity; do not repoint a frozen local project. Run a small fully signed Aevum flow with real confirmed activation/funding/anchor/submission/acceptance/claim/dispute/timeout receipts and conservation measurements before closing G1. These flows require client tUSD8 and tQDAY for actors who submit; dedicated wallet funding/balances and the complete current smoke are verified in the live report. Never reuse local test keys. Public gas estimation and wallet review happen at preparation time, not from simulated constructor gas alone.

## Read current deployment without signing

Run `node scripts/verify-aevum-live.mjs` from the dependency checkout after copying the committed public manifests, journal and proofs. This verifier has no keystore or signer and sends zero transactions. It binds canonical receipts, actual bytecode/dependencies, manifest/terms root, three scoped proofs, exact balances, zero allowance and fees. It does not claim an explorer source-publication badge or independent audit.

The running local API/worker are already configured. To restore the verified public deployment selection after a local development restart:

```powershell
Copy-Item deployments/aevum/runtime.public.env.example .env.aevum-runtime
$privateConfig = Join-Path $env:LOCALAPPDATA 'GuildFlow/secrets/github.env'
docker compose --env-file .env.aevum-runtime --env-file .env.local-evidence --env-file $privateConfig up -d --no-deps api worker web
```

The public template contains only nine network/address/code-hash settings. Evidence encryption and App credentials remain separate private local files; never print or commit them. This is localhost development hosting connected to public Aevum, not a hosted production-authentication acceptance. Local Anvil projects retain their original immutable identities; create a separate project for a different chain/deployment. Signing keys never enter FastAPI, Next.js or the worker.
