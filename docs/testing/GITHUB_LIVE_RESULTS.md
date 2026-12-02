# Live GitHub evidence checkpoint — 2026-12-02

## Confirmed public anchor and revocation

Owner unlocked the existing lead keystore locally. Actual public transaction [0x910c8064af0763442c5cf681baefdadd4eb4bd0b6c00d415e4cf990ec822e969](https://explorer-test.qday.info/tx/0x910c8064af0763442c5cf681baefdadd4eb4bd0b6c00d415e4cf990ec822e969) succeeded. Gas used 79298 at 1 gwei: **0.000079298 tQDAY**. No token transfer or redeployment. [Separate public journal](github-aevum-anchor.json).

`node docs/testing/live-github-acceptance.cjs confirm-anchor` confirmed the batch through the real scoped API, then independently verified Merkle inclusion, canonical receipt/block, transaction calldata/value, registry bytecode, matching event and on-chain root with two confirmations. [Independent report](github-anchor-independent.json). Source authentication and quality/financial acceptance remain separate.

`... disconnect` executed the explicitly requested project-grant revocation: integration active=false, fresh import rejected with HTTP 409 / GITHUB_DISCONNECTED, anchored evidence/proof remained CONFIRMED and unchanged. This revokes the local project grant; GitHub App installation remains installed and restricted to its original read-only repository. Further collection requires owner project reauthorization, not a bypass.

`node docs/testing/post-anchor-conservation.cjs` passed fresh pinned-block reconciliation: all seven wallets plus escrow total 5,000,000 token units; escrow balance/client allowance zero. Native balances plus original 25-transaction fees and the new anchor fee equal the original 1 tQDAY baseline. Total fees **0.007086883 tQDAY**, remaining native **0.992913117 tQDAY**. The protected settlement API still reports 2,000,000 = 1,600,000 paid + 400,000 refunded, zero outstanding. [Actual balances and basis](post-anchor-conservation.json).

`GUILDFLOW_QA_GITHUB=1 node docs/testing/aevum-browser-read.cjs` exercised the actual authenticated evidence UI and its verify-inclusion/anchor API action at 1440×900, 768×1024 and 390×844: three screenshots, zero axe/page errors/overflow, no transaction. [Browser report](github-anchor-browser-read.json). This is not a wallet-extension transaction test.

Earlier preparation observations below are historical and superseded by the actual receipt above.

Actual external integration, not GitHub HTTP fixtures. Owner completed OAuth in Chrome. Stored grant: installation 187102220, repository 1476520714, active=true. Contributor GitHub identity 171326675 matches the authenticated author of synthetic private PR #1 in ursuswh-metamorphic/GuildFlow-Evidence-Demo. Existing App remains metadata/pull_requests read only; no duplicate App or public repository was created.

`GUILDFLOW_BUILD=<locked NTFS copy> node docs/testing/live-github-acceptance.cjs collect` passed actual PR ingestion, numeric identity/repository checks, canonical bytes/Keccak, private snapshot Keccak, identical-import deduplication, batch construction and independent OpenZeppelin-compatible Merkle verification. Raw snapshot remains encrypted/private and was not exported to Git or logs. [Machine-readable checkpoint](live-github-acceptance.json).

- Evidence ID: `0x696df6a6bc2f7ff80c47b04ddf35444ff3ae0406bdbd6ed7b30e9d6590a2ac9e`, SOURCE_VERIFIED.
- Batch ID: `fd9124c7-8acd-402c-a308-aac0a4a26d2c`.
- Root: `0x73f84f62bb82e629b1458025acdf5954eb30d9de8d5e0d5d9d418aac9749aa50`.
- Fresh prospective milestone/task; existing terminal settlement terms/history unchanged.

Initial acceptance-driver attempts stopped at canonical-byte verification because CommonJS require returned the canonicalize package's ESM namespace. Resolved its default export; repeated real collection reused the same evidence/batch and passed. Production collector canonicalization was correct and unchanged. Error output now reports sanitized phases/status only, never request headers.

## Scoped anchor preparation

`python -m scripts.aevum_github_anchor --dependencies <locked copy>` passed actual unsigned RPC simulation, runtime hash, constructor registry binding, fixed project/milestone/contributor and balance checks. [Unsigned preflight](github-anchor-preflight.json): gas limit 95158 at 1 gwei, estimated maximum 0.000095158 tQDAY, operator hard cap 0.001 tQDAY. Amount transferred is zero; no token approval, funding, redeployment or distribution. Root not yet anchored. No new public transaction receipt exists.

Prepared `scripts/run-github-evidence-anchor.ps1` uses only the existing lead encrypted keystore after ValidateOnly checks; owner enters its existing password locally. Reuses the journal-before-send, chain/nonce/receipt verifier in aevum_operator. Separate journal github-aevum-anchor.json; original 25-transaction journal remains untouched. Requires clean committed source and interactive owner console. Default mode cannot unlock/sign/broadcast. [Targeted tests](github-anchor-tests-20261202.txt): 24 passed (9 new scoped adversaries plus 15 existing sender tests), one pre-existing Starlette warning. Counts are not added to historical complete-suite results. Ruff format/check passed. Initial copy/format commands used the wrong working directory and failed; corrected paths passed. One initial unsigned import encountered an Application Control DLL-load failure; normal retry passed without changing security settings.

Owner authorization for testnet testing persists; hidden password entry remains necessary. After signing, verify actual receipt/canonical block, confirm/export the batch through API and independently verify the on-chain commitment. Do not call this anchor completed before that evidence exists.

## Remaining live gates and earlier console observations

Anchor and project-level revocation are now PASS as documented above. New webhook receiver delivery/deduplication still lacks a verified fresh receipt; GitHub App installation-level revocation was not performed. MetaMask bind is verified; wrong-network detection is manual owner-reported PASS without an independent UI capture. Other extension transaction, rejection/replacement and account-switch scenarios remain partial. No AI implementation or whole-P0 completion is claimed.

Console follow-up: owner first run stopped after ACL/Foundry output and never reached hidden input; no anchor journal or Python signer process was found. Changed only the validation child to -NonInteractive/DEVNULL stdin/captured non-secret output, leaving parent getpass uncaptured. Added progress and exit-code diagnostics. Real validation returned without unlocking; 27 scoped/adversarial tests passed. Exact prior process termination cause remains unproven. Browser wallet binding is now independently verified in DB; anchor broadcast/receipt is still pending.

New webhook tunnel isolation passed; requested redelivery still lacks a verified new receiver receipt. Import deduplication PASS is distinct from webhook redelivery/deduplication acceptance. Project disconnection/revocation remains pending until the anchor/proof demonstration is preserved; reauthorization needs owner OAuth and must not be silently bypassed. Actual MetaMask screenshot confirms expected address/domain/chain and a pending bind-signature request; it does not establish successful binding or complete TC19. Owner handles reject/confirm prompts in Chrome profile ursuswh. No private keys/seed phrases enter browser automation or chat.
