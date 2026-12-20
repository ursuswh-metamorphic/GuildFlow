# Interaction selection

Compare the extended records linked in [06](06_INDEPENDENT_PROTOTYPES.md). Each variant completed 35 of 35 scripted actions, leaving no task-count advantage. Each phone median uses four peak offsets at 320, 360, 390 and 430 CSS px. Visibility counts require the full output rectangle inside the viewport.

| Study | Phone median peak px | Fits at height 800, phones | Fits at 440, phones | Decision |
|---|---:|---:|---:|---|
| Elm | 860 | 0/4 | 0/4 | Keep separate held amount and outcomes. Avoid leading with arithmetic on phone. |
| Fern | 852.5 | 0/4 | 0/4 | Keep PR provenance and missing information adjacent. Avoid unbounded disclosure stacking. |
| Iris | 1179.5 | 1/4 | 0/4 | Keep request attribution and uncertainty close to the draft. Avoid putting a full conversation before resolution. |
| Oak | 205 | 0/4 | 0/4 | Best original for scroll depth. Use as a starting point only. |
| Folio | 326 | 4/4 | 0/4 | Prefer for integration. It preserves results with a smaller scroll cost than Pair. |
| Pair | 564.5 | 4/4 | 0/4 | Retain as a comparison for document-heavy review. |

At 390, Oak's input lies near the bottom edge and the [split is below the viewport](concepts/oak/decision.png). A lower peak alone would select a layout that omits the consequence from view. Folio trades 121 px of additional median peak for visible amounts across the four normal phone heights. This decision is a task-specific engineering choice. The [frozen weighted review](14_BENCHMARK_PROTOCOL.md) still applies independently to the integrated app.
