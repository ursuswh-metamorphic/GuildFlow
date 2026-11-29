# Concept QA — 2026-11-29 ICT

Scope: isolated HTML/CSS/JS design exploration only. No approval or production integration is implied.

Protected Settlement regression, 2026-11-29: unchanged exploration suite rerun, **37 passed in 44.5s**. Output: [protected-settlement-design.txt](../testing/protected-settlement-design.txt). No production UI was added and G-DESIGN remains unapproved. Original visual inspection and screenshots below remain the same design artifacts.

Command: `npm run test:design` in C:/Users/USER/AppData/Local/Temp/GuildFlow-phase0-20261129. Playwright 1.65.1, Chrome 158.0.8127.37, one worker. Final full run: **37 passed in 37.5s** after the revisions below. CI uses Playwright Chromium; remote CI has not run.

Automated suite: 37 tests covering 3 directions × 3 default screens × 3 viewports (27), 3 directions × 3 alternative states with desktop/mobile and dialog keyboard checks (9), selection/disabled wallet-action/retry behavior (1). 45 full-page screenshots under docs/design/qa, with viewports 1440×900, 768×900 and 390×844. Checks: no document horizontal overflow, no runtime page errors for default screens, axe WCAG A/AA/2.1/2.2 tagged violations, dialog Escape/focus return, explicit synthetic banner and disabled financial execution. No automated violations were found in the successful run.

## Manual screenshot inspection and revisions

| Finding | Action / verification |
|---|---|
| Mobile financial metadata and source details were too small even though automated contrast checks passed. | Increased wallet/amount/status/detail font sizes and regenerated all screenshots; full browser suite passed after that revision. |
| Empty/loading/RPC-error headers incorrectly reused “Agreement v1 / pinned funded milestone” from default fixture. | Replaced with Draft/no funded commitment or Financial state unavailable/actions disabled. Regenerated state screenshots. |
| Mobile overview hid the sidebar’s testnet/no-value label. | Added Aevum TESTNET / no real value to the persistent synthetic-fixture banner on every screen and assertions to all default-screen checks. |
| Local fonts differ from proposed Inter. | Documented actual system-font fallbacks; no claim of downloaded/rendered Inter. Final font asset/license pending selection. |

Screens manually opened during review: all three desktop overviews; A evidence desktop; B settlement desktop; C settlement/evidence mobile; A overview mobile; A error desktop; B empty mobile; C loading mobile. Layout/type/number hierarchy, long addresses, stacked receipt and explicit mock/unavailable labels were inspected. Automated checks cover the remaining enumerated variants; no separate human reviewer or user preference test was performed.

## Limits / future G-UI

Text-glyph navigation and typographic logo are exploration placeholders; final icon family is Lucide. No task editor, real filter interaction, wallet, auth, source fetch, proof verification or payment action exists. No wrong-chain/insufficient-balance/signature-rejection live flows are claimed tested. Browser tests validate the design artifact, not TC21 for the finished application. Full keyboard traversal, screen-reader use and live financial states require the approved implementation. G-DESIGN is pending explicit user choice and DESIGN.md approval; G-UI remains open.
