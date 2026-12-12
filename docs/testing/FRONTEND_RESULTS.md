# Modern Guild frontend verification

12 December saved-result follow-up: [actual live-model readback](alignment-live-browser.json) shows job3899d4e8 SUCCEEDED/CURRENT, one earlier provider call, INSUFFICIENT_EVIDENCE. Three1440/768/390 saved-result component screenshots pass axe/page-error/overflow; no new model call, saved job, wallet or financial request in this browser run. Readable metadata quote and explicit empty missing-checklist guidance preserve the exact original span/result in optional inspection. Actual desktop/mobile images inspected. This supersedes the earlier no-live-feature statement only for the separately approved one-call metadata job.

Actual keyboard follow-up: [Tab/Enter/Space](alignment-keyboard.json) passed technical inspection open/close, consent toggle, skipping disabled submission and evidence-change consent reset. Programmatic start focus plus real key navigation, zero new model/job/wallet/financial request. Full manual assistive-technology coverage remains open.

12 December metadata continuation: [actual disclosure preview](alignment-browser.json) passed at 1440/768/390, zero axe/page errors/overflow, with readable selected metadata, explicit destination/consent and optional JSON. Disabled provider blocks submission; changing selection removes the reviewed disclosure/consent. Three component captures were visually inspected and dense choices refined with existing Modern Guild styles. No render interception, actual model call, wallet request, saved assessment or financial mutation is claimed. [Complete workflow tests/failures](ALIGNMENT_WORKFLOW_RESULTS.md). The earlier actual prompt14 success/proposal UI is separately documented in [product report](../PRODUCT_COMPLETION_REPORT.md); older pending-success statements below retain their date.

2026-12-10 release review: **30 actual authenticated local Docker screens plus nine read-only Aevum screens** passed at 1440/768/390: zero axe WCAG A/AA violations, page errors or horizontal overflow. These used actual services/records, no render interception, model calls or wallet requests. Selected desktop/mobile/tablet screens were visually inspected. [Local report](final-product-browser.json), [Aevum report](final-aevum-product-browser.json), [screens](../design/release/). Official tUSD8 labels require the configured chain/token identity; local 31337 uses MOCK. Immediate skip-link focus colors fix an observed 1.44:1 intermediate contrast defect without changing Modern Guild identity. The actual failed HTTP-413 job now has human-readable guidance and optional technical details. Complete successful model presentation, extension payment/recovery and manual assistive-technology acceptance remain open; automated axe is not full accessibility certification.

2026-12-02 replacement follow-up: recovery honors the owner's supplied speed-up hash, reviews the previous hash, calls explicit nonce-bound readback and shows immutable broadcast history. Production build/local rollout passed; actual local auth/project plus controlled receipt fixtures passed pending→confirmed, mismatch feedback and Escape. 1440/768/390 history screenshots: zero axe/page errors/overflow and zero wallet calls. [Current report](TRANSACTION_REPLACEMENT_RESULTS.md). Owner disconnect/reconnect is manual owner-reported PASS; no actual MetaMask replacement is claimed.

2026-12-02 wallet follow-up supersedes the historical pending notes below: actual MetaMask Cancel screenshot PASS, corrected EIP-712 signature independently verified in backend, wrong-network/account-switch manual owner-reported PASS. Added explicit domain schema at the wallet wire boundary with frozen-digest verification; normalized signing errors and rendered binding failures inside the modal. Four controlled browser cases passed against actual local APIs; they are separate from real extension evidence. [Results, screenshots and remaining actual transaction gates](WEBHOOK_METAMASK_HARDENING.md). Modern Guild tokens/layout/artwork preserved.

Actual Aevum follow-up: authenticated Client and Resolver browser reads passed against real 44005 contracts/settled payments, with six 1440/768/390 screenshots, zero page exceptions/overflow/automated axe violations. [Public-chain UI report](aevum-browser-read.json), [receipts/conservation](AEVUM_LIVE_RESULTS.md). This is read-only browser verification; real MetaMask signing/rejection remains pending.

Phase 3 supersedes the original authoring limitations: agreements, milestone revisions, revenue allocation, scope changes and parties now use guided forms with optional technical inspection. Private dispute narratives render side by side after canonical hash/scope verification. Wallet transactions include native gas-balance and simulation checks. Approved fonts, colors, artwork and layout are preserved.

Actual Phase 3 QA: 24 authenticated responsive screenshots, zero page exceptions and zero automated axe violations; actual browser/Anvil settlement conserved 2 mock tokens = 1.6 paid + 0.4 refunded. Populated resolver and recovered payment-review checks passed at 1440/768/390 widths. [Current exact commands, failures and limits](PHASE_3_RESULTS.md); [screenshots and accessibility output](../design/production/phase3/). Real MetaMask extension interaction remains pending; explicit wallet-provider failure fixtures are not extension acceptance evidence.

The approved Concept C is implemented in the existing Next.js application. Production UI requests actual API data. The v2 gallery remains the visual reference. Owner approval closes G-DESIGN. P1 Copilot remains deferred.

## Implemented surfaces

| Surface | Actual integration |
|---|---|
| Landing, login and onboarding | Email request/verification, HttpOnly session, CSRF recovery, invitation acceptance, guild and project creation |
| Wallet | EIP-1193 account selection, chain check, readable personal-sign challenge, verified binding and revocation |
| Guild and projects | Scoped lists with cursor continuation, project selection, explicit parties, invitations, milestone authoring, task criteria/status and revision checks |
| Agreements | Readable immutable versions and comparison, milestone amounts/timers/fallback, manifest composer, advanced full-manifest authoring, freeze, advisory proposals/votes, independent commitment checks, EIP-712 signing and activation confirmation |
| Evidence | Provenance filtering, private text upload, authorized PR import, immutable batches, canonical-record detail, local hash/Merkle checks, backend anchor verification and private exports |
| Escrow and client portal | Confirmed-block funds and exact six-decimal amounts, fixed payee shares, preparation/review, wallet approval, pending/confirmed status, recovery by request ID/hash |
| Resolution | Scoped disputed shares, authorized case exports, reason/decision commitments, bounded award preparation, resolver navigation and separate settlement claim |
| Settings and GitHub | Session termination, wallet binding management, OAuth identity link, official installation route, explicit repository grant and disconnection |

The Phase 3 guided forms cover party management, existing milestone revision, proposal scope changes and complete-manifest creation. The backend still enforces funded immutability and role restrictions. Authorized exports remain available alongside inline private case narratives.

## Commands and evidence

Dependencies/builds used an NTFS temporary checkout because a direct exFAT installation on G: produced ENOSPC. Native Foundry postinstall also failed on Windows shell syntax. The frontend build checkout used `npm ci --ignore-scripts`. Linux Docker uses the ordinary locked installation.

- `npm run typecheck -w @guildflow/web` passed.
- `npm run build` passed on retry after the Windows Next worker exited with code 3221226505. Linux `docker compose build web` also passed.
- `node docs/testing/frontend-commitments.cjs` passed the shared agreement golden vector and seven modified commitment/domain rejection cases.
- `node docs/testing/frontend-check.cjs` passed real SMTP, session, wallet binding, guild/project creation, reload, logout and 24 responsive screenshots.
- `node docs/testing/frontend-accessibility.cjs` passed the landing/sign-in axe scan with zero violations and 22 passed rules.
- `node docs/testing/frontend-states.cjs` passed injected session delay/failure, unavailable wallet actions and recovery.
- `node docs/testing/frontend-chain.cjs` exercises the complete local agreement/evidence/acceptance/payment/dispute path. Its persisted [receipt report](frontend-chain.json) records final status, transaction hashes and conservation.

The checks use the installed Playwright/Chrome pair. Set `GUILDFLOW_PLAYWRIGHT` to a Playwright package path and `GUILDFLOW_BUILD` to the dependency checkout for the fixture signers and verification libraries. Production packages are pinned in the workspace lock.

The initial browser test used an invalid email domain and failed validation, then used a synthetic example.com identity. A label locator was narrowed to the project selector. Mobile sign-out and pending-role navigation issues were corrected. The local chain test initially advanced time into the future and triggered RPC_STALE. The test now waits through the real 60-second challenge window. A second fixture correction submits the disputed contributor's own evidence before opening the case. Those rejected attempts caused no successful unauthorized financial transition.

## Remaining integration and review work

Aevum remains configurable through the backend deployment and the wallet's selected chain. A public deployment, live signing/broadcast and real Aevum receipts require separate authorization and funded user-controlled test wallets. Live GitHub OAuth/repository readback requires the operator App credentials and installation. Those external services were not substituted with synthetic production activity.

The test wallet adapter signs actual Anvil transactions. Wallet extension-specific rejection/replacement UI and broad browser/device/assistive-technology coverage remain to be evaluated. Existing backend and contract unit/fuzz suites belong to their prior implementation reports. This frontend change does not modify their financial rules.

## Local application

```powershell
docker compose up -d --build web
```

Open http://localhost:3000. The server-only `GUILDFLOW_API_ORIGIN` selects the backend origin, defaulting to loopback for host development and http://api:8000 in the web container. Configure the API's exact allowed origin and secure cookie/TLS settings for hosted testnet use. No private key is configured in the frontend.

## Final integration corrections

The real recorded-case screenshot exposed a strict UUID response serialization failure in GET project disputes. Returning the ORM UUID object fixed the response without changing schema or financial policy. The PostgreSQL-backed settlement API suite passed **21 tests**, including a new recorded-case/outsider-access regression. The first invocation skipped because its test database variable was absent; the configured rerun had zero skips and one existing Starlette deprecation warning.

The [local receipt report](frontend-chain.json) passed with **2.000000 funded = 1.600000 paid + 0.400000 refunded**, outstanding zero. It records eleven fixture/support/settlement transaction hashes. Browser activation and acceptance were independently confirmed through their application routes. The assigned-case read was then rechecked after the serialization fix at all three viewports. A confirmed wallet request was recovered by ID, displayed with its exact share, and inspected at all three sizes.

Final Linux web builds succeeded. One cached Docker image export failed because a parent snapshot was missing. A clean build recovered; no Docker volumes or existing chain data were pruned. The local API and web containers were recreated from the updated source.

Targeted commands also passed:

- `node docs/testing/frontend-role-read.cjs` verified recorded-case serialization, real resolver session, restricted navigation and three layouts.
- `node docs/testing/frontend-payment-read.cjs` verified confirmed-request recovery, explicit amount, three dialog layouts and Escape.
- `pytest tests/test_settlement_api.py -q` with `GUILDFLOW_TEST_DATABASE_URL` pointed to local PostgreSQL passed 21 tests in isolated temporary schemas.

There are 34 application PNGs, including the retained pre-fix resolver error capture. [Visual review](../design/production/VISUAL_QA.md) links the final evidence. Final wallet review presents the financial commitment before technical JSON. Resolution records show paid/refunded amounts with canonical chain data behind a disclosure; new dispute/award documents select an eligible scoped share.
