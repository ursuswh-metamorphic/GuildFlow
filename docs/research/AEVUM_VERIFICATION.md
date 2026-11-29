# Aevum and hackathon verification — 2026-11-29 ICT

## Official source review

- [Challenge](https://qday.io/builder-challenge): public source repository, working Aevum payment flow/integration evidence, runnable demo/prototype or packaged Docker, project documentation. Solo or teams 2–4. Build window 16 November–11 December 2026. Submission 11 December 08:00 UTC = **15:00 ICT**. Top five live demo: 15 December 06:00 UTC = 13:00 ICT, 3–5 minutes.
- [Chain parameters](https://wiki.qday.info/Knowledge/reference/chains): chain 44005 / 0xABE5, RPC https://rpc-test.qday.info, explorer https://explorer-test.qday.info, gas tQDAY / 18 decimals.
- [Token list](https://wiki.qday.info/Knowledge/reference/tokens): tUSD8 0x456569838f1d43009A91ebA4263147Afd7233483, 6 decimals. Config lives only in packages/blockchain/chains/aevum.json; business core has no Aevum-specific behavior.
- [Developer guide](https://wiki.qday.info/Knowledge/technical/developer-guide/smart-contract-development/): standard EVM development tools. [Payment development](https://wiki.qday.info/Knowledge/technical/developer-guide/payment-development) explicitly says the QDay SDK/CLI is planned for Q1 2027 and not published. Do not install sample package names as a dependency.
- [Official starter guide V2](https://drive.google.com/file/d/1QvkDX_lgbnKh4wZHc-gWMpWsn8YdHCOu/view): followed the challenge page’s download link, downloaded 236,122 bytes, extracted all 8 pages using bundled pypdf. Local PDF/extract under ignored docs/research/downloads; not redistributing its content. It confirms the deadline, token, team sizes and submission requirements. Checklist includes a public repo opening logged-out, no secrets, runnable README, demo video link without login and all members registered. We have not registered or submitted anything.

## Real read-only RPC observations

Initial PowerShell JSON-RPC checks returned:

| Method | Actual result |
|---|---|
| eth_chainId | 0xabe5 |
| eth_blockNumber | 0x42c188 |
| eth_getCode(tUSD8, latest) | nonempty, 2,994 hex-string characters including 0x = 1,496 code bytes |
| eth_call decimals() | 0x…0006 = 6 |

Reproducible script: `npm run smoke:aevum`; machine-readable report: docs/testing/aevum-readonly.json. That command has no signer or write method. Its PASS means expected chain/token code/decimals only. It does not prove token transfer behavior, confirmation depth, deployment opcode compatibility, contract security or end-to-end payments.

## Resource inconsistencies / limits

- The starter guide has stale/general references to Sepolia and explorer.qday.info as well as an alternate DoraHacks numeric URL; the current chain page and live RPC agree on Aevum 44005 and explorer-test.qday.info. All integration/deploy checks must retain that network. No testnet funds requested yet.
- Starter-guide judging text emphasizes autonomous agents, scoped smart-account sessions and agentic payments. GuildFlow’s normative specs deliberately prohibit AI signing and use EOAs. This is a **competition-positioning uncertainty**, not permission to add autonomous financial authority. Proposed action: ask organizers whether the Decentralized Payments / business-payment flow is judged appropriately without agent execution. No message has been sent.
- Challenge FAQ allows standard libraries/boilerplate; starter eligibility wording says all code during build window. Keep source/build history and dependency notices. Do not import an earlier finished product.
- The public DoraHacks URL returned HTTP 405 to the web tool; a later ordinary HTTPS GET to https://dorahacks.io/hackathon/qday/detail returned **200** (290,823 response bytes). Registration and user eligibility are still unverified. Page reachability is not evidence this user is registered.
- Faucet root could not be fetched by the web tool; a later ordinary HTTPS GET to the guide’s https://faucet.qday.info/en returned **200** (20,223 response bytes). No dedicated public test-wallet address or signing session is supplied, no faucet request/claim, deploy or transfer was made. Live transactions remain a G0/G1 dependency. Never request private keys in chat.
- Current MinIO public images failed from Docker Hub (repository unavailable) and Quay (401). Resolved for local synthetic development by building official source commit `9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a` (RELEASE.2025-10-15T17-29-55Z), with digest-pinned Go/base images. Optional Compose profile `storage` uses loopback ports 19000/19001. Authenticated synthetic round trip passed and anonymous access returned 403 (docs/testing/storage-smoke.json). No customer evidence bytes are stored. Upstream maintenance/security, encryption-at-rest and supported hosted private S3 remain review dependencies before real evidence use.

## Registry-slice read-only verification

Official network/token pages were rechecked 2026-11-29 and still identify chain 44005, tQDAY gas and the same six-decimal tUSD8. The faucet page is reachable but actual claim requirements, allocation and receipt remain unverified. The owner supplied the GitHub remote and explicitly authorized review-branch pushes; registration, license selection and hackathon submission are separate open actions.

Actual opcode creation eth_calls returned `invalid opcode: MCOPY` (-32000) and `0x2a` for PUSH0. Keeping Paris and OZ Contracts 5.4.0 allowed the complete registry constructor simulation to pass on the real Aevum RPC. Reproducible command: `npm run aevum:preflight`; current block/hash, token code hash, compiler, creation hash and simulation runtime are in testing/aevum-registry-preflight.json. No account was funded or connected; the script cannot broadcast. See ADR 0003 and operations/AEVUM_DEPLOYMENT.md.

This simulation is stronger compatibility evidence than local compilation, but it is not a deployment, finality check, token transfer or payment acceptance. No Aevum transaction exists. No production/mainnet or real-money action is authorized or performed.

## Protected Settlement suite preflight

Actual `npm run aevum:suite -- preflight` on 2026-11-29 verified chain 44005 and official six-decimal token, then executed all three compiled constructors at block 4389505 (`0x1192044895f26aede065e3592f2d4b696297260fc261b5d210ca62eece63370a`). AgreementRegistry, EvidenceRegistry and MilestoneEscrow returned nonempty runtime successfully using Solidity 0.8.30 / Paris / OZ 5.4.0. Evidence/escrow dependencies were temporary eth_call state overrides, never deployed addresses. [Actual read-only report](../testing/aevum-suite-preflight.json): transactions empty. Sequential unsigned preparation requires confirmed predecessor manifests; public wallet/gas/receipt acceptance remains open.
