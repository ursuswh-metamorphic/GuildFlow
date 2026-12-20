# Review candidate · edition

**Partial. Keep in draft.** Windows Chrome production build SdG19q8xJpA_jL1_rvDEC. [Baseline and thresholds](00_BASELINE_AUDIT.md) · [seven iterations](07_ITERATION_LOG.md) · [open questions](10_REMAINING_LIMITATIONS.md).

Three fresh agents independently reviewed anonymous renders. Simulated judgments only. Each read both versions at four widths and two common pairs at native size (tablet dashboard and narrow escrow) plus a third pair at 390 (discussion, dispute or sign-in respectively). First view varied by judge. [Seeded order](arena/edition/order.json), [mapping](arena/edition/key.json), [ballots with control ratings](arena/edition/votes.json). A is edition. B is the matched V2.2 control. The nine sections are repeated measures. Ties count as zero wins. No significance or human preference follows from these votes.

| Gate | Judge 1 | Judge 2 | Judge 3 | Result |
|---|---:|---:|---:|---|
| Craft ≥9.2 | 9.2 | 9.2 | 9.2 | Pass |
| Identity ≥9 | 9.3 | 9.4 | 9.3 | Pass |
| Type and composition ≥9.2 | 9.0 | 9.1 | 9.1 | **Fail** |
| Consistency ≥9.2 | 8.9 | 9.0 | 9.0 | **Fail** |
| Preference ≥70% | 8/9 | 8/9 | 9/9 | Pass, 25/27 (92.6%), one loss and one tie |
| Critical visual defects observed | 0 | 0 | 0 | None in sample |

| Width | V2.2 | V2.3 |
|---|---|---|
| 1440 | [Before](arena/edition/B-1440.png) | [After](arena/edition/A-1440.png) |
| 768 | [Before](arena/edition/B-768.png) | [After](arena/edition/A-768.png) |
| 390 | [Before](arena/edition/B-390.png) | [After](arena/edition/A-390.png) |
| 320 | [Before](arena/edition/B-320.png) | [After](arena/edition/A-320.png) |

## Evidence behind the votes

- All three connected the numbered [landing](views/edition/landing-390.png) layers with the changing workspace mark. The shorter [sign-in](views/edition/onboarding-320.png) heading fits one line. Judges 1 and 3 questioned the outlined second action. The entered-token check in [motion QA](08_MOTION_AND_INTERACTION.md) covers the state missing in the ballot.
- The [tablet dashboard](views/edition/dashboard-768.png) names the denominator and fits the ledger link. All preferred the aligned compact [escrow](views/edition/escrow-320.png) legend, warning and hatched disputed share. P2 trade-off on initial visibility of allocations. Judge 1 asked for a direct jump. The test clicks the warning and requires the affected row in view with the refresh message.
- [Agreement before](views/control/agreement-320.png) and [after](views/edition/agreement-320.png) split the panel. Judge 1 preferred the old separated cells and extra visual gap. Judge 2 found the old rule balanced the new hierarchy. Judge 3 preferred separation of page and version by type family. Adding height here risks hiding signer context again.
- All preferred the [discussion](views/edition/discussion-390.png) quote, uncertainty and adjacent draft action, the bounded [evidence record](views/edition/evidence-320.png), and the different line patterns on [signed and proposed scope](views/edition/change-320.png). Judge 1 found the previous uncertainty warning stronger.
- The [split](views/edition/dispute-390.png) puts deadline and payee near the field and aligns both amounts. Judge 1 flagged excess desktop whitespace. Judge 2 flagged the desktop warning repetition and icon-only refresh. Judge 3 flagged diagram label size. These P3 findings qualify the consistency and composition scores.

Recordings for [landing before](views/control/landing.webm) / [after](views/edition/landing.webm), [client before](views/control/CLIENT.webm) / [after](views/edition/CLIENT.webm), [resolver before](views/control/RESOLVER.webm) / [after](views/edition/RESOLVER.webm). Decoded [client frames](views/edition/CLIENT-frames.png) include viewport changes.

## Verification

[Command output excerpts](test-results.txt). npm run check:generated, npm run typecheck, npm test (69/69), npm run build passed. From backend, uv run --frozen ruff check . and uv run --frozen ruff format --check . passed (241 files formatted correctly). No separate frontend lint script. Earlier local Playwright run via node node_modules/@playwright/test/cli.js test --output=test-results/legacy23 passed 37/37. That suite refreshes historical screenshots. Its local run predates final styling. Check GitHub Actions for the exact pushed revision.

From apps/web run node node_modules/next/dist/bin/next start -H 127.0.0.1 -p 3197. Run these from the repo root in PowerShell with the Chrome channel and Playwright FFmpeg installed. Use a disposable local database for the final command with GUILDFLOW_TEST_DATABASE_URL set. For control captures use the V2.2 frontend and the V2.3 harness.

```powershell
node scripts/visual23.mjs edition
node scripts/arena23.mjs edition control edition
node scripts/feedback23.mjs
node scripts/contact23.mjs views/edition/CLIENT views/edition/landing views/edition/RESOLVER feedback/no-preference feedback/reduce
$env:GF_VISUAL23='1'
$env:FRESH='1'
$env:NODE_OPTIONS='--max-old-space-size=4096'
node scripts/ux-roles.mjs after-stress
node scripts/ux-roles.mjs after
node scripts/lead22.mjs
node scripts/v2-onboarding.mjs
$env:GF_BROWSER_MEMORY='1'
$env:GF_PHASE='after'
Push-Location backend
uv run --frozen python -m pytest -q tests/test_browser_memory.py
Pop-Location
```

- [Before](views/base/metrics.json) and [after](views/edition/metrics.json) each have 40 renders, zero document overflow and zero axe findings with WCAG 2.0/2.1 A and AA tags. Four widths for these captures. Keyboard and reduced motion passed.
- [42 navigation observations](regression/benchmarks/after-workflow.json), [standard](regression/benchmarks/after-actions.json) and [stress](regression/benchmarks/after-stress-actions.json) combined 21/21 completed, 70 scripted actions. [Lead](regression/benchmarks/lead.json) rejection, creation and invitation passed. Session, retry and denial checks passed at 320, 360, 390, 430, 768, 1024 and 1440. Browser memory integration passed on local PostgreSQL with a Starlette TestClient deprecation warning. No regression found within coverage.

## Source inventory relative to b03721c

- apps/web/app/layout.tsx loads print.css for the editorial system and motion.css for motion preferences. icon.svg supplies the mark.
- apps/web/components/plates.tsx draws the interactive three-layer example. workspace.tsx integrates the landing, measured project disclosure, navigation, evidence, reconciliation summary and missing-review anchor.
- In the same directory intelligence-workspace.tsx places the source before the action. terms-impact.tsx clarifies signer context. dispatch.tsx passes the resolution deadline to case-fields.tsx for the grouped preview.
- scripts/visual23.mjs, arena23.mjs, feedback23.mjs and contact23.mjs capture the comparisons. scripts/browser-memory.mjs, lead22.mjs and ux-roles.mjs route evidence to the V2.3 folder under GF_VISUAL23 and account for the revised UI. No API, contract, authorization or settlement rules changed.
