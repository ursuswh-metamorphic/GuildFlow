# Round 3 · How much comparison should persist?

[Folio](concepts/folio/index.html) combines Oak's single open pane with an attribution to message 1, a short signed scope summary and the funded M1 criterion beside the amount. [Pair](concepts/pair/index.html) additionally keeps the full version comparison expanded during inspection. It centers the active control while Folio uses nearest alignment. The variants also differ in phrasing. The test compares complete interactions and cannot isolate a causal effect of the extra pane.

| Peak scroll Y in CSS px | 320 | 360 | 390 | 430 | 768 | 1024 | 1440 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Oak](concepts/oak/visibility.json) | 228 | 205 | 205 | 185 | 0 | 0 | 0 |
| [Folio](concepts/folio/results.json) | 349 | 326 | 326 | 306 | 0 | 0 | 0 |
| [Pair](concepts/pair/results.json) | 708 | 576 | 553 | 533 | 199 | 199 | 199 |

At 390 the [Folio worksheet](concepts/folio/decision.png) and [Pair worksheet](concepts/pair/decision.png) both show Kai's 0.100000 and Lin's 0.200000 refund. Pair keeps more contractual text visible above the proof. Folio needs 227 px less peak offset on this sequence. All three widths at or above 768 show the result at normal height in both variants. Prefer Folio for this bounded task while retaining the ability to reopen the comparison.

## Residual failure

All four short-height checks fail on both variants after the resize. Revealing a result on entry alone cannot guarantee it stays visible when viewport height changes. In integration, check the focused amount and both outcomes on resize, move only as needed and verify that focus remains editable. Repeat with long amounts and cancel. A 440 px browser viewport is a proxy for occlusion. It does not reproduce a native keyboard or prove reading comprehension.

The [V2.1 reference](../redesign-v2.1/screenshots/after/preview-320.png) scrolls to the preview for capture. It is unsuitable as an automatic visibility control. Compare actual app tasks on identical fixtures separately in the product benchmark.
