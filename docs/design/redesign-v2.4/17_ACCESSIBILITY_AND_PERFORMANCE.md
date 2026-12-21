# Accessibility and measured cost

[Final Chrome data](views/label/metrics.json) covers ten states at 320×740, 390×844, 768×900 and 1440×900. Zero horizontal document overflows and zero reported violations for axe WCAG 2.0/2.1 A/AA tags across 40 captures. The separate [role matrix](regression/benchmarks/after-actions.json) adds 360, 430 and 1024. Neither test substitutes for physical devices or assistive technology. The compact header keeps text labels at 14px with 44px control height. The proof icon has a text equivalent. A single button opens the record.

[Keyboard and motion](feedback/checks.json) covers three states per preference. After Tab, Space selects Evidence. Enter opens the separate example disclosure. Normal marker and translation transitions use 200 and 260 ms. Reduced motion uses zero for both. The controls stay at y=633. See [normal frames](feedback/no-preference-frames.png) and [reduced frames](feedback/reduce-frames.png). No FPS, screen reader or human reaction time claim.

## Matched local runs

Build a clean V2.3 archive at 3f0bca7 with `npm ci --ignore-scripts --no-audit --no-fund` and `npm run build`. Start the baseline at 3198 and candidate at 3197. Run `node scripts/perf24.mjs label` from the candidate checkout. [Raw paired samples](render-label.json) alternate order across ten fresh contexts per build. Local production medians in ms follow.

| Metric | V2.3 | Final | Interpretation |
|---|---:|---:|---|
| First contentful paint | 62 | 56 | Local cache and ordering matter |
| Initial style and layout | 41.934 | 37.559 | Chrome counters |
| Interaction style and layout | 1.743 | 6.129 | Added 4.386 ms |
| Click to second animation frame | 4.95 | 6.60 | Added 1.65 ms, synthetic input |
| Landing shift | 0 | 0 | No observed movement |

The [viewport harness](summary.json) recorded a single landing paint of 492 ms on V2.3, 608 on settled and 516 on final. This triggered paired testing. Do not use a single run or the upper-middle frame sample in that file to estimate typical performance. Median encoded script plus stylesheet bytes went from 232,381 + 14,642 to 233,595 + 15,680. Increase of 2,252 bytes, 0.91%. No additional runtime package. The interaction cost rose in relative terms but remained within the frozen absolute budget.

## Project loading

Repeat `node scripts/visual24.mjs baseline --stability` and `node scripts/visual24.mjs label --stability`. At fixed desktop size wait 1.5 seconds before selecting the synthetic project, then sum shifts excluding recent input. This diagnostic differs from field CLS.

| Trial | Client | Resolver |
|---|---:|---:|
| [Baseline](views/baseline/stability.json) | 0.1224 | 0.1107 |
| [Failed paragraph height reservation](views/press/stability.json) | 0.1834 | 0.1268 |
| [Workspace reservation](views/settled/stability.json) | 0.0458 | 0.0325 |
| [Final](views/label/stability.json) | 0.0458 | 0.0325 |

Wait for settlement data or error before suggesting the next role action. Keep navigation available and reserve space in the workspace and navigation footer. The final capture stays below 0.1. The local data does not establish field CLS or INP.
