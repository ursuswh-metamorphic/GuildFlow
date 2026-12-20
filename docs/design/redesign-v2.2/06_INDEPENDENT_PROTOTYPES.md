# Runnable studies and raw evidence

Open a local HTML file below. The initial four are independent studies. Folio and Pair are follow-up variants. Each runs on synthetic data without wallet access. The saved inputs, captures and JSON files link the measurement to the corresponding variant.

| Study | Initial captures | After entering 0.1 at 390 | Browser records |
|---|---|---|---|
| [elm](concepts/elm/index.html) | [390](concepts/elm/390.png) · [1440](concepts/elm/1440.png) | [Decision](concepts/elm/decision.png) | [Run](concepts/elm/results.json) · [Visibility](concepts/elm/visibility.json) |
| [fern](concepts/fern/index.html) | [390](concepts/fern/390.png) · [1440](concepts/fern/1440.png) | [Decision](concepts/fern/decision.png) | [Run](concepts/fern/results.json) · [Visibility](concepts/fern/visibility.json) |
| [iris](concepts/iris/index.html) | [390](concepts/iris/390.png) · [1440](concepts/iris/1440.png) | [Decision](concepts/iris/decision.png) | [Run](concepts/iris/results.json) · [Visibility](concepts/iris/visibility.json) |
| [oak](concepts/oak/index.html) | [390](concepts/oak/390.png) · [1440](concepts/oak/1440.png) | [Decision](concepts/oak/decision.png) | [Run](concepts/oak/results.json) · [Visibility](concepts/oak/visibility.json) |
| [folio](concepts/folio/index.html) | [390](concepts/folio/390.png) · [1440](concepts/folio/1440.png) | [Decision](concepts/folio/decision.png) | [Run](concepts/folio/results.json) |
| [pair](concepts/pair/index.html) | [390](concepts/pair/390.png) · [1440](concepts/pair/1440.png) | [Decision](concepts/pair/decision.png) | [Run](concepts/pair/results.json) |

## Replay in a disposable checkout

Use the root lockfile, local Chrome and [study22.mjs](../../../scripts/study22.mjs). These commands overwrite captures and JSON for the specified studies.

```powershell
$env:RECHECK='1'
node scripts/study22.mjs elm fern iris oak
Remove-Item Env:RECHECK
node scripts/study22.mjs folio pair
```

The original four results files predate the visibility probe. Preserve them. Use the added visibility records for cross-variant comparisons. All six variants completed five scripted actions at each of seven widths. The script compares, drafts, opens proof, enters an amount and cancels. It checks rendered result nodes, question text, a refund substring and amount clearing. It does not assert every word, inspect user intent or prove a transfer. No document overflow flag was recorded in the sampled steps.

The extended harness checks whether the entire result rectangle fits vertically after 100 ms, then resizes widths below 768 to 440 px high for another 100 ms. This differs from the DOM visibility assertion. The peak is maximum observed window scrollY across the whole sequence, including the resize and cancellation. It does not count touch gestures or total scrolling distance. Elapsed ms include scripted delays. Do not compare first-run and extended timings as human speed.
