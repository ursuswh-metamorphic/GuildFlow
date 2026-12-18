# What V2 already does and where it slows people down

Reference UI at 7133082c24ca64db25e75cba7c2d7b50d830318d. See the [protocol](04_EXPERIMENTAL_PROTOCOL.md), [client trace](screenshots/base/client.zip), [task rows](benchmarks/base-workflow.json) and [landing metrics](benchmarks/base.json). Replay the V2 build with the V2.1 harness, `node scripts/ux-roles.mjs base` and `node scripts/v2-performance.mjs base` on port 3197 in an isolated checkout to avoid overwriting evidence.

| Chrome width | Completed | Clicks | Sum of timed task intervals, ms | Landing LCP, ms |
|---|---:|---:|---:|---:|
| 1440 | 6 | 12 | 752 | 444 |
| 1024 | 6 | 12 | 371 | 164 |
| 768 | 6 | 18 | 502 | 148 |
| 390 | 6 | 18 | 535 | 152 |
| 320 | 6 | 18 | 493 | 156 |

30/30 disclosures succeeded. The 78 scripted clicks include 18 menu opens. A shortcut could save those 18 without bypassing any decision. The 2,653 ms total includes automation and browser scheduling, excludes setup and comparison reversal and cannot measure reading speed. The landing probe reported 235,153 encoded bytes, 772,512 JS bytes, 45,953 CSS bytes and CLS 0 at each width. Single local measurements are sensitive to warm caches and ordering.

## Navigation audit

- [Entry](screenshots/base/landing-390.png) and [home](screenshots/base/client-home-320.png) establish identity and role. A change request would demonstrate the link between AI, agreement, delivery and settlement. Keep project selection, authentication, account and wallet controls outside the frequent project shortcuts.
- Work, discussion, terms, evidence, escrow and home each need a menu detour at all three smaller widths. Retain full navigation including activity, notices and less frequent setup. Test direct access against the extra vertical space.
- Intelligence exposes saved analysis, sources, freshness and human decisions. An uncertainty still needs manual transfer back to conversation. Preserve human authorship and hold a question locally for review.
- [History](screenshots/base/comparison-1440.png) and [proposal](screenshots/base/proposal-390.png) show changes. Comparing strings and counting signatures still asks the reader to identify affected obligations and missing signers.
- [Proof](screenshots/base/proof-390.png) and [acceptance](screenshots/base/client-390.png) already support inspection and blocked review. Preserve these checks and distinguish statement, source and acceptance.
- [Dispute](screenshots/base/resolver-390.png) requires manual citations and mental subtraction for an award. Group by funded milestone and recipient. Keep exact values and move secondary identifiers behind disclosure only where safe.

These observations concern synthetic fixtures. Neither the supplied assessment nor V2's internal concept rating measures customer comprehension, wrong-turn rates or the ability to discover a next action independently.
