# Browser owner setup — 2026-12-02

Use Chrome and the newly created dedicated test wallet. Existing six encrypted keystore keys must remain outside the browser. Never send recovery phrases, private keys, encryption passwords or OAuth codes to the agent.

## Copy the public wallet address

1. Open Chrome's Extensions menu and MetaMask; unlock it locally.
2. Select the new test account using the account selector.
3. Click the Ethereum/EVM address under the account name to copy it. If several chain addresses are shown, choose Ethereum/EVM, not Solana/Bitcoin.
4. Send only the full `0x` address (40 hexadecimal characters after the prefix). Do not use Export private key.

Official reference: [MetaMask copy address guide](https://support.metamask.com/managing-my-wallet/accounts-and-addresses/how-to-copy-your-metamask-account-public-address-/).

Aevum configuration remains chain 44005, RPC https://rpc-test.qday.info, symbol tQDAY and explorer https://explorer-test.qday.info. Address validation/balance checks and exact test funding must precede new browser transactions. Owner handles extension unlock, network consent and signing. No mainnet assets are required.

## Finish the existing repository grant

The contributor identity was already mapped to numeric GitHub account 171326675. This does not grant project repository access. As of this check the database contains one linked identity and zero active repository grants.

The form had a verified defect: POST returned an authorizationURL but the UI ignored it. It now navigates to that URL. Production-image browser regressions prove successful navigation and a denied request remaining on the form; these tests use fixtures, not real GitHub consent.

Local blocker: localhost:3000 currently serves Excalidraw. Release that port before using this flow; closing only its browser tab may leave the server running. Do not enter GuildFlow login codes into the unrelated application. The agent will start GuildFlow's already-built web container after the port is available. API/worker/database/Mailpit are running with preserved data. Do not change the registered callback or create another App merely to work around the port conflict.

1. Open http://localhost:3000 once it displays GuildFlow. Keep the hostname `localhost` throughout the OAuth flow.
2. Sign in as `aevum-contributor-1-lead-1cd15772413e@example.com`. Read the latest sign-in code locally at http://localhost:18025 and enter it only in GuildFlow.
3. Select project `Aevum protected settlement 1cd15772413e`, then Settings & integrations.
4. Under **Authorize an installed repository**, enter **Installation numeric ID 187102220** and **Repository numeric ID 1476520714**, then Save. The corrected form redirects to GitHub.
5. Complete the existing `guildflow-evidence` authorization as `ursuswh-metamorphic`. Installation remains restricted to the private `GuildFlow-Evidence-Demo` repository with metadata/pull_requests read permissions.
6. Wait for the localhost callback to report identity/repository authorization verified. Return to GuildFlow and refresh. The connection should name `ursuswh-metamorphic/GuildFlow-Evidence-Demo` as Connected.
7. Report completion without sending codes, cookies or tokens. The agent independently checks the stored grant before collecting PR #1.

Already prepared through actual local API: a new unsigned prospective milestone and assigned contributor task, recorded in testing/live-github-acceptance.json. Terminal funded terms/history remain unchanged. Next automated steps after consent: authenticated PR readback, numeric mapping, private snapshot/hash verification, duplicate-import check and independent Merkle proof. Fresh anchoring still requires bounded local keystore signing; the helper does not sign or broadcast. Actual extension tests remain separate from controlled provider fixtures.
