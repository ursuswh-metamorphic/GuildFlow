# Browser owner setup — 2026-12-02

Use Chrome and the newly created dedicated test wallet. Existing six encrypted keystore keys must remain outside the browser. Never send recovery phrases, private keys, encryption passwords or OAuth codes to the agent.

Current checkpoint: Chrome profile **ursuswh**, wallet **0x2b019e2d429926a0c0678f13cae8818428cce800** is already bound and its real EIP-712 signature is backend-verified. Cancel has an owner screenshot; wrong-network/account-switch are manual owner-reported PASS. Do not repeat completed binding/signing or activate/fund the signing-only project. Original payment history is preserved. [Actual scope and remaining cases](../testing/WEBHOOK_METAMASK_HARDENING.md).

Owner subsequently confirmed disconnect/reconnect reached **Bind this wallet**: manual owner-reported PASS, no independent extension capture. Close that modal; no new signature or binding is required. Local replacement recovery is now implemented and tested with explicit RPC/receipt fixtures, not an actual MetaMask speed-up. [Exact current evidence and limits](../testing/TRANSACTION_REPLACEMENT_RESULTS.md).

GuildFlow remains http://localhost:3000. **Mailpit is now http://localhost:28025** after Windows reserved the old port. Read codes only locally. The isolated webhook's current URL is in [webhook-current.json](../testing/webhook-current.json); OAuth callback is unchanged.

## Copy the public wallet address

1. Open Chrome's Extensions menu and MetaMask; unlock it locally.
2. Select the new test account using the account selector.
3. Click the Ethereum/EVM address under the account name to copy it. If several chain addresses are shown, choose Ethereum/EVM, not Solana/Bitcoin.
4. Send only the full `0x` address (40 hexadecimal characters after the prefix). Do not use Export private key.

Official reference: [MetaMask copy address guide](https://support.metamask.com/managing-my-wallet/accounts-and-addresses/how-to-copy-your-metamask-account-public-address-/).

Aevum configuration remains chain 44005, RPC https://rpc-test.qday.info, symbol tQDAY and explorer https://explorer-test.qday.info. Address validation/balance checks and exact test funding must precede new browser transactions. Owner handles extension unlock, network consent and signing. No mainnet assets are required.

## Optional future repository reauthorization

The contributor identity is mapped to numeric GitHub account 171326675. Actual project authorization, PR collection, source proof, public anchor and project-disconnect acceptance passed. The grant is intentionally disconnected after the revocation test, so there are zero active grants. Do not reauthorize just to inspect existing proof or retry a webhook; the following steps are needed only for future imports.

The form had a verified defect: POST returned an authorizationURL but the UI ignored it. It now navigates to that URL. Production-image browser regressions prove successful navigation and a denied request remaining on the form; these tests use fixtures, not real GitHub consent.

Resolved on 2026-12-02 after explicit owner authorization: Excalidraw's 158-element canvas was exported to a private temporary .excalidraw file outside Git; its identity-checked CLI stopped only server PID 28340. GuildFlow's existing corrected web container now serves localhost:3000; actual page title is GuildFlow — independent teams. API readiness returned ready with database/worker/RPC checks true. No volume was removed and no OAuth callback or App was replaced.

Owner supplied browser wallet `0x2b019e2d429926a0c0678f13cae8818428cce800`. Actual canonical-block readback at Aevum block 4662292 found 0 native units and 0 tUSD8 units, no account contract code. See testing/browser-wallet-readback.json. This is public-address verification, not proof of browser connection, key control or signing. Keep zero balances for the insufficient-balance checks first; funding needs a separate exact test plan. No funds were transferred.

1. Open http://localhost:3000 once it displays GuildFlow. Keep the hostname `localhost` throughout the OAuth flow.
2. Sign in as `aevum-contributor-1-lead-1cd15772413e@example.com`. Read the latest sign-in code locally at http://localhost:28025 and enter it only in GuildFlow.
3. Select project `Aevum protected settlement 1cd15772413e`, then Settings & integrations.
4. Under **Authorize an installed repository**, enter **Installation numeric ID 187102220** and **Repository numeric ID 1476520714**, then Save. The corrected form redirects to GitHub.
5. Complete the existing `guildflow-evidence` authorization as `ursuswh-metamorphic`. Installation remains restricted to the private `GuildFlow-Evidence-Demo` repository with metadata/pull_requests read permissions.
6. Wait for the localhost callback to report identity/repository authorization verified. Return to GuildFlow and refresh. The connection should name `ursuswh-metamorphic/GuildFlow-Evidence-Demo` as Connected.
7. Report completion without sending codes, cookies or tokens. The agent independently checks the stored grant before collecting PR #1.

The prospective milestone/task and actual PR evidence were already prepared and anchored; see [live results](../testing/GITHUB_LIVE_RESULTS.md). Terminal funded terms/history remain unchanged. No additional anchor, keystore unlock or OAuth consent is required for the completed scenario. Actual extension transaction tests remain separate from controlled provider fixtures.

## Local receiver recovery

The current isolated webhook is https://minerals-tvs-pool-coleman.trycloudflare.com/api/v1/webhooks/github, backed by loopback port 28080. Public isolation passed (root 200, /docs and /api/v1/me 404, forged HMAC 401). Actual redelivery and before/after database dedup passed; [receipt](../testing/github-redelivery-verified.json), [durable counts](../testing/github-redelivery-db.json). The temporary hostname stays stable only while its tunnel process runs. A restart-stable named tunnel requires owner Cloudflare authentication; no account or domain was fabricated.

From backend, run `python -m scripts.restore_webhook_tunnel` to prepare a new bounded receiver if the process expires. It uses only the existing checksum-verified cloudflared and private App credentials, verifies public isolation before updating the existing hook, and exports no credentials. Use `--origin https://<existing-host>.trycloudflare.com` only to reuse an already-running receiver. Then run `python -m scripts.verify_github_redelivery --receiver https://<verified-host>.trycloudflare.com/api/v1/webhooks/github --redeliver` and require actual delivery verification, not just queue acceptance.

For this Windows machine, the ignored `.env.windows-local` contains `GUILDFLOW_MAILPIT_HTTP_PORT=28025`. `docker compose --env-file .env.windows-local up -d --no-deps mailpit` starts only Mailpit; do not replace the API/worker's existing Aevum/secret configuration with this port-only file. SMTP remains 127.0.0.1:11025. No database, Mailpit or administrative endpoint is exposed through the tunnel. Compose's default HTTP port stays 18025 for other environments and CI.
