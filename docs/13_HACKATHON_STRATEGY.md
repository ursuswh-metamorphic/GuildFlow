# 13 — Aevum Builder Challenge strategy
Verified public official pages 29/11/2026 (see links). Starter kit contents and user registration/submission status remain separate verification items. Actual RPC/faucet receipts, three deployed contracts and complete 2 tUSD8 payment/dispute flow are now verified in testing/AEVUM_LIVE_RESULTS.md; this is no claim of hackathon submission. No other hackathon deployment in v1.

## Official constraints
- Free online; solo or team 2–4. Build period 16/11–11/12/2026; submission closes 11/12 08:00 UTC = 15:00 ICT. Demo Day top 5: 15/12 06:00 UTC = 13:00 ICT, 3–5 minute live demo.
- Prize pool 1,500 USDT (800/500/200). Required: working tUSD8 payment flow on Aevum, public GitHub, Aevum integration evidence, working live demo/prototype or runnable Docker, project docs. See official starter kit for final checklist.
- Position as business payments / Decentralized Payments or Payroll and Vesting if organizer confirms appropriate category. Do not imply employment payroll compliance. Core: evidence-backed milestone escrow + direct-to-contributor split.

| Judging criterion | Pts | Demo evidence |
|---|---:|---|
| Innovation | 20 | Agreement version pinned to funding; evidence-to-settlement |
| Technical quality/platform | 15 | actual Aevum contracts, tUSD8, proofs, tests |
| Real-world utility | 15 | freelancer collaboration and payment risk; qualitative evidence only |
| Safety/trust/controls | 15 | rejected unauthorized change, selective freeze, bounded resolver |
| UX/presentation | 15 | design research, clear signer/payee roles, responsive UI |
| Demo | 10 | end-to-end real testnet transactions |
| Documentation | 10 | reproducibility, architecture, evidence, limits |

## Network config (official)
| Setting | Value |
|---|---|
| Name | QDay Aevum testnet |
| Chain ID | 44005 / 0xABE5 |
| RPC | https://rpc-test.qday.info |
| WS | wss://rpc-test.qday.info |
| Explorer | https://explorer-test.qday.info |
| Gas | tQDAY, 18 decimals |
| Test stablecoin | tUSD8, 6 decimals |
| tUSD8 contract | 0x456569838f1d43009A91ebA4263147Afd7233483 |
| Faucet | https://faucet.qday.info |

Before deploying: check official config again, `cast chain-id --rpc-url "$AEVUM_RPC_URL"`, `cast code "$TUSD8_ADDRESS" --rpc-url "$AEVUM_RPC_URL"`, `cast call "$TUSD8_ADDRESS" 'decimals()(uint8)' --rpc-url "$AEVUM_RPC_URL"`, gas/balance and smoke transaction. Verify compiler EVM support; do not assume latest opcodes. Claim test tokens through official faucet with dedicated wallets. Never share private keys; no actual USDT/USDC or real funds. If blocked, document and contact organizer. Keep Anvil mocks separate from Aevum deployment.

## Demo script (3–5 min, prepare pre-funded fixture and live actions)
0:00–0:30 problem: client payment passes through one person, evidence scattered. 0:30–1:10 show signed 3-person split and terms, deposit tUSD8 with explorer. 1:10–1:50 show actual GitHub source verified, anchor proof and evidence timeline. 1:50–2:20 show scope proposal v2, already funded v1 locked. 2:20–3:10 demonstrate unauthorized action denied, one tranche disputed while others claim. 3:10–4:00 resolver decision, fixed payouts and balance reconciliation; explorer. 4:00–4:30 USP and limitations/next steps. For time windows use pre-existing signed demo fixtures, clearly identify pre-recorded vs live; do not bypass timers or stage synthetic traction.

## Submission checklist
- Registration, track and eligibility confirmed; build history and any reused code disclosed; ask organizer if later reuse across contests; no assumed permission.
- Public repo with appropriate license, README, `.env.example` no secrets, setup/run commands, architecture/workflows, known limits.
- Deployed addresses and chain ID, tx hashes for funding/anchor/payout/dispute, source commit, explorer links, actual tests.
- Working hosted interface or runnable Docker image; demo account/invite instructions; testnet labels; video and pitch if requested by starter kit.
- Verify DoraHacks submission receipt before internal deadline. Do not claim submitted without confirmation.

## Sources
- Official challenge: https://qday.io/builder-challenge
- Announcement: https://qday.io/news/aevum-builder-challenge-1
- Network: https://wiki.qday.info/Knowledge/reference/chains
- Tokens: https://wiki.qday.info/Knowledge/reference/tokens
- Developer payments: https://wiki.qday.info/Knowledge/technical/developer-guide/payment-development

Long-term: Aevum testnet is not production payment infrastructure. Consider Celo/Base after validation and audit; same EVM codebase with new deployment config, independent escrow per chain/project. No bridge or multichain feature now.
