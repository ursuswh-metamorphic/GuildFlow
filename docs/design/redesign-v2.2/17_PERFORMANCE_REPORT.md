# Local Chrome performance

Production Next builds, 7 widths, new browser contexts, intercepted unauthenticated session and local assets. The frozen runs use three samples per width. A second trial alternates ports and reverses viewport order across four rounds with distinct resource signatures. [Paired raw data](benchmarks/paired-loads.json) and [overall plus width medians](benchmarks/summary.json). All times in ms. Heap and assets in bytes.

| Metric | Baseline 21 | Integrated 21 | Alternating 28 each |
|---|---:|---:|---:|
| LCP | 180 | 228 | 204 → 212 |
| CLS | 0 | 0 | 0 → 0 |
| Navigation to load event | 118.8 | 150.2 | 137.2 → 140.2 |
| Decoded scripts | 785525 | 795092 | — |
| Decoded CSS | 47597 | 51304 | — |
| Encoded script and CSS bodies | 238905 | 242519 | 238964 → 242519 |
| Used JS heap | 5697738 | 5723235 | 5690750 → 5727749 |
| Email link through two frames | — | — | 45.5 → 42.5 |

Alternating medians changed by 3.9% for LCP, 2.2% for navigation and -6.6% for the link interaction. These are local samples with variable scheduling, cache and process load. The interaction includes Playwright and two animation frames. It is not field INP. The short observation window cannot detect late shifts. Heap is a Chromium estimate. For work inside the application see [task latency](15_BEFORE_AFTER_RESULTS.md).

The integrated build delivered 9567 additional decoded JS bytes and 3707 additional CSS bytes. Encoded bodies changed by 1.5% in the alternating trial. Accept that cost for draft protection, explicit comparisons and precise previews in review. The workspace shares the landing bundle. Keep the shared amount renderer, avoid new runtime libraries and profile route splitting on constrained devices before adding heavier review tools. No field speedup claim.

The separate runs showed a 48 ms LCP increase and a 31.4 ms load increase. When both builds ran in the same interval, the baseline itself shifted from 180 to 204 ms and from 118.8 to 137.2 ms. That movement suggests environmental variation. Alternation narrows the observed gap to 8 and 3 ms without proving the cause. Retain both comparisons.
