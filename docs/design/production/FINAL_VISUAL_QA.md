# Modern Guild visual QA — 2026-11-29

2026-12-02 populated live evidence follow-up: actual authenticated SOURCE_VERIFIED evidence → Inspect batch proofs → Verify inclusion and anchor rendered “Integrity true · anchor confirmed true” at 1440/768/390 widths. Three screenshots under aevum-contributor-1-lead-*.png, zero axe/page errors/overflow; mobile screenshot inspected. [Actual browser report](../../testing/github-anchor-browser-read.json). New state remains visually consistent with Modern Guild; no restyling. This test sent no blockchain transaction and used an isolated read-only browser, not the owner's MetaMask profile.

Approved DESIGN.md identity preserved: existing typography, navy/lime palette, original artwork and editorial layouts. No production restyling or new design direction was introduced.

Executed `phase3-browser-qa.cjs` against actual localhost web/API/PostgreSQL/SMTP configured for Aevum 44005. It created a fresh empty synthetic QA project, bound an ephemeral test identity using a controlled signing provider, reloaded its actual session and signed out. It did not sign financial commitments or broadcast transactions.

**24 screenshots**: landing plus Workspace, Project & milestones, Agreement center, Evidence center, Escrow ledger, Resolution file, Settings & integrations at 1440×900, 768×1024 and 390×844. All have zero axe violations, zero page errors and no document horizontal overflow. [Per-screen axe results](final/accessibility.json), [run log](../../testing/final-p0-visual.txt). Screenshot files are in [final/](final/).

Inspected the actual narrow agreement screenshot: fields and review actions remain readable and stacked; funded-term warning and scope-change stages remain visible. Existing actual Aevum client/resolver reads were refreshed at the same widths: six screenshots, zero axe/page errors/overflow, no transaction. See [actual-chain browser log](../../testing/final-p0-browser.txt).

`frontend-states.cjs` also passed controlled session outage/loading/disabled-wallet/recovery checks. These are injected fixtures, not a reported service outage. The first final QA attempt failed because the test used an overly strict select label; the second found a hardcoded Anvil chain assertion. Both QA selectors were corrected; no product behavior changed. [Initial failure](../../testing/final-p0-visual-first-failure.txt).

Limits: automated axe and screenshot review do not certify complete accessibility. This run does not cover every populated builder/dialog state, real wallet extension prompts, screen-reader navigation, every keyboard interaction or live GitHub SOURCE_VERIFIED content. Earlier frontend reports retain their separately executed guided-builder and error-state evidence. Final manual assistive-technology and owner browser-wallet acceptance remain open. UI quality and P0 are not declared complete solely from these screenshots.
