# Regression record

Windows production, Chrome with local fixtures. See [captured excerpts](tests.txt). CI at the pushed revision is independent of these logs. No real login, publication or transfer.

| Command from repository root | Observed result |
|---|---|
| npm run check:generated | OpenAPI, ABI, vectors current. Initial PowerShell redirection treated a colon as a drive name, corrected path and ran again. |
| npm run typecheck, npm test, npm run build | Passed, 69 tests, four static pages. Final build V5HNEnUcpSm5DcLzCq5e1. |
| node scripts/visual24.mjs label | 40 renders at 1440×900, 768×900, 390×844 and 320×740. Empty violation arrays for WCAG 2.0 and 2.1 A/AA tags. No horizontal document overflow. |
| node scripts/feedback24.mjs | Three example choices in normal and reduced motion. Tab, Space, Enter, token active styling checked. The settled run initially read zero translation from the wrong SVG ancestor. Selecting the nearest data-selected group measured 260 ms. The corrected test passed on settled and label. |
| node scripts/ledger24.mjs | [Eight scenarios](ledger-test.txt) on dashboard and ledger. The first check misread scientific notation. A later 5/8 result exposed an obsolete exact phrase assertion after the subtotal changed. The revised oracle checks the precise disputed value and note visibility. |
| node scripts/v2-onboarding.mjs | Session pending, synthetic expired link, retry, empty workspace and denial at seven widths. [Loading](states/loading-390.png), [error](states/expired-390.png), [empty](states/empty-390.png), [denied](states/denied-390.png). |
| node scripts/ux-roles.mjs after-stress then node scripts/ux-roles.mjs after | Normal and adverse captures at 320/360/390/430/768/1024/1440. [Seven standard tasks](regression/benchmarks/after-actions.json), [fourteen stress tasks](regression/benchmarks/after-stress-actions.json), 21 completed with 70 scripted actions. [42 navigation observations](regression/benchmarks/after-workflow.json). |
| node scripts/lead22.mjs | Synthetic rejection, creation, invitation at seven widths. [Measurements](regression/benchmarks/lead.json). |
| From backend, uv run --frozen python -m pytest -q tests/test_browser_memory.py | Local PostgreSQL fixture, one pass and one Starlette TestClient deprecation warning. |

Start Next from apps/web using node node_modules/next/dist/bin/next start -H 127.0.0.1 -p 3197. Check that the served HTML references the current .next/BUILD_ID. An earlier attempt left the folio listener serving HTML after a rebuild. The missing assets produced a landing timeout. Stopped that listener, started the matching build and repeated all affected captures. Set GF_VISUAL24=1, FRESH=1, NODE_OPTIONS=--max-old-space-size=4096 for role captures. Use a disposable local GUILDFLOW_TEST_DATABASE_URL, GF_BROWSER_MEMORY=1 and GF_PHASE=after for the browser integration.

For matched comparisons, serve the original V2.3 build and run node scripts/visual24.mjs baseline. Restore the candidate server, capture label and run node scripts/arena24.mjs closing baseline label. The full seven-width suite was repeated on label after the compact header, desktop pairing and loading changes. Ruff check passed and Ruff format --check reported 241 files already formatted. See Actions for backend, contract and legacy browser suites on the pushed SHA. The standalone npm project has no separate web lint script.
