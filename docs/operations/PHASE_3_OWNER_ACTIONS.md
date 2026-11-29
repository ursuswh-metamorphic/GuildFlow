# Phase 3 live integration — owner actions

Owner authorized and completed testnet-only distribution, deployment and the complete bounded E2E scenario: 25 confirmed public transactions, 2 = 1.6 paid + 0.4 refunded, zero outstanding/escrow/allowance. No further wallet unlock or faucet action is needed for this run. [Actual addresses, receipts and remaining gates](../testing/AEVUM_LIVE_RESULTS.md). Historical preparation: Faucet funding is verified: Deployer has 1 tQDAY and 5 tUSD8. The new gas plan needs no further faucet claims: 0.02 tQDAY for each other wallet, 2 tUSD8 for Client, deployer reserve 0.9 tQDAY. See [current run and local password instructions](../testing/AEVUM_LIVE_RESULTS.md). Older faucet/zero-balance observations below are historical. P1 remains deferred.

## Wallet setup

Owner completed all six hidden password prompts. Six distinct public addresses were verified against encrypted-file-hash-bound cache, and all keystore ACLs passed. Public manifest: [wallets.public.json](../../deployments/aevum/wallets.public.json). Keystores remain under LOCALAPPDATA/GuildFlow/keystores/aevum on NTFS, outside Git, granting only the current Windows SID and SYSTEM. No password/private key was collected, logged or broadcast. Do not regenerate these wallets. Resume is idempotent and uses the existing public cache without unlocking when encrypted file hashes match.

| Role | Public Aevum address |
|---|---|
| Deployer | 0xa0de621ab649ec66fe9e27f145fd4c519d52a90c |
| Client | 0xa010c0ec690b94febf22a92e7ef2f49819a9383e |
| Contributor 1 / Team Lead | 0x0f12709ae4bb04d12ff4a40d8832ccefac5a3ff9 |
| Contributor 2 | 0xe59264f89ac10fa40e5e3e0aaf09e876014a6562 |
| Contributor 3 | 0x2cfa0c5219c3130e2b3e01b25cc89e13d8df057e |
| Resolver | 0x9bf1b664091cbcce6932f5898c716edcfcd910c2 |

Actual pinned-block RPC check at block 4429815: all six are EOAs with nonce zero, 0 tQDAY and 0 tUSD8. [Balance evidence](../testing/aevum-wallet-balances.json). Repeat `node scripts/aevum-wallet-status.mjs` after faucet provisioning. Deployment spends tQDAY only; no tUSD8 is needed by the deployer, contributors or resolver before funding. Client needs at least the sum of the unanimously signed milestone budgets in official tUSD8. A 2 tUSD8 smoke budget is proposed, matching the scale of the local browser scenario; it is not yet a signed financial commitment. Provisioning target: one 5 tQDAY faucet allotment for each submitting role, plus at least 2 tUSD8 for the client if that smoke budget is selected. The 5 tQDAY target is faucet convenience, not a measured minimum. Exact gas deficits are recomputed by unsigned preparation after committed source and confirmed predecessor deployments; fees may change.

Actual unsigned registry preparation from clean commit `750d10fe637097d74134f05fd5eecd8e85c6110c`: estimated gas 1,211,907; buffered limit 1,454,289; quoted gas price 1 gwei. Deployer deficit for **this registry creation only** is **0.001454289 tQDAY**. [Unsigned public request](../../deployments/aevum/registry-unsigned.json). `readyForBroadcast=false`; CLI exit 1 is the expected insufficient-gas gate, not a broadcast failure. The file's expectedContract is a nonce-derived prediction, never a deployed address. Reprepare against the final committed source and fresh nonce/fees before any separately authorized signing. EvidenceRegistry and MilestoneEscrow preparation requires the actual confirmed predecessor receipts; their totals are not fabricated or included in this registry-only cost.

The invisible agent consoles were closed; owner launched the helper directly through Win+R. Completion also exposed an Array.Address() member collision and Windows PowerShell JSON-array nesting; both are fixed. Re-running against the six existing cached wallets requires no password and sends no transaction.

Official network: chain 44005, RPC https://rpc-test.qday.info, native tQDAY (18 decimals), explorer https://explorer-test.qday.info. Official tUSD8: 0x456569838f1d43009A91ebA4263147Afd7233483, 6 decimals. Sources: [chain parameters](https://wiki.qday.info/Knowledge/reference/chains), [token list](https://wiki.qday.info/Knowledge/reference/tokens).

## Faucet, inspected without claiming

1. Open the [official faucet](https://faucet.qday.info/en). Select tQDAY or tUSD8.
2. The current tQDAY UI shows 5 tQDAY per claim and a 24-hour cooldown. It requires Connect Wallet; no address-entry field is shown before connection.
3. Its recipient FAQ states the connected wallet is the default recipient and another address may be entered. This allows an existing browser wallet to send faucet tokens to dedicated keystore addresses without importing those keystores into a browser.
4. The FAQ states a mainnet-balance check applies to the recipient. Eligibility/threshold and successful claims are not verified. This project authorizes no real-money purchase, mainnet funding or payment; obtain an official developer alternative if the dedicated recipient is ineligible.
5. Use the six addresses above: request gas for every submitting role and tUSD8 for the client. Recheck actual balances before unsigned deployment preparation. The tUSD8 per-claim amount was not verified; do not assume it equals tQDAY's amount.

The faucet was read only: no wallet connected, claim submitted or transaction observed. MetaMask extension-specific UX testing remains later owner work.

The [official Builder Challenge FAQ](https://qday.io/builder-challenge) says no ETH or stablecoin holding is required, whereas the current faucet UI's recipient FAQ mentions a mainnet balance check. This external eligibility inconsistency is unresolved; do not buy or fund mainnet assets to work around it. The same official challenge page documents an alternative for verified members of the [official Discord](https://discord.gg/bYPhjmrSfK): run `/faucet` with a public wallet address once in `#faucet`, for 1 tQDAY and 5 tUSD8. This alternative has not been claimed or tested here; do not assume six repeated claims are allowed. Ask the official team to provision the six dedicated testing addresses if either path refuses them. The docs' embedded on-chain faucet itself requires initial gas, so it cannot bootstrap these zero-balance wallets.

## GitHub, actual configuration

Private synthetic repository: ursuswh-metamorphic/GuildFlow-Evidence-Demo. App guildflow-evidence, ID 5977196, installation 187102220. Verified permissions: Metadata read and Pull requests read only. Runtime token is narrowed to repository ID 1476520714. Actual synthetic PR #1 was created and read back through the App.

App secrets are stored in a private ACL-restricted github.env under LOCALAPPDATA/GuildFlow/secrets, outside Git. Do not print this file or container environment. Use scripts/verify_github_app.py to verify public metadata only. Its --redeliver flag requests a synthetic delivery retry; --webhook-url accepts only a verified webhook-only HTTPS tunnel.

Last verified GitHub-checkpoint receiver: https://boats-mill-var-replies.trycloudflare.com/api/v1/webhooks/github. Recheck its process/hostname before resuming GitHub OAuth/webhook acceptance; this Aevum run does not establish current tunnel availability. The earlier hostname expired during the runtime interruption. The App URL was updated through authenticated configuration and the new receiver returned HTTP 200. Only webhook POST and a static description are exposed; /docs, /api/v1/me, health/admin/RPC/database/Mailpit are not proxied. Quick Tunnel hostnames survive only while the process runs. A persistent named hostname needs owner Cloudflare account/domain configuration before longer tests. [Cloudflare limits](https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/).

OAuth callback stays private and stable at http://localhost:3000/api/v1/integrations/github/callback; local loopback is the existing explicit development exception. No application login/session endpoints are exposed through the tunnel. Sign in locally, use Settings & integrations → Connect GitHub identity and approve the App in the same browser session. Then authorize the exact installation/repository for the lead's test project. These interactive grants are still pending; installation authentication alone does not establish contributor identity mapping.

One real signed pull_request delivery was encrypted, persisted and processed UNMATCHED because no authorized task/PR binding exists yet. After OAuth/repo authorization, assign the synthetic task, import PR #1, validate the numeric author mapping, build the evidence batch, verify its proof and test duplicate delivery/disconnection. No live SOURCE_VERIFIED record or application evidence batch is claimed yet.
