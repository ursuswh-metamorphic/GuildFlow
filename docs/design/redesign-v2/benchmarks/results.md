# Decision record · 18 December 2026

[Protocol](methodology.md) frozen at 80fa77e. The jury scored the revised prototypes independently before the final nested-target and attribution corrections. Agent scores are ordinal design judgments. No human usability, conversion or satisfaction measurement. The integrated build has measurements only, no inherited score.

| Design | Workflow /25 | Identity /20 | Trust /15 | Learn /10 | AI /10 | Access /10 | Perf /5 | Maintain /5 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Astryx | 20 | 14 | 13 | 6 | 8 | 8 | 3 | 4 | **76** |
| a | 21 | 17 | 14 | 7 | 7 | 8 | 4 | 3 | **81** |
| b | 23 | 19 | 13 | 9 | 8 | 9 | 5 | 4 | **90** |
| c | 21 | 17 | 13 | 8 | 10 | 7 | 5 | 3 | **84** |
| d | 22 | 15 | 15 | 8 | 9 | 8 | 4 | 4 | **85** |

## Matched navigation exercise

| Run | Completed /30 | Clicks | Mean automated ms per pair | Single HTML bytes | Mean file load ms |
|---|---:|---:|---:|---:|---:|
| Astryx | 30 | 78 | 83.7 | — | — |
| a | 30 | 60 | 53.8 | 11658 | 47.2 |
| b | 30 | 60 | 39.8 | 11646 | 48.2 |
| c | 30 | 60 | 42.7 | 10396 | 46.9 |
| d | 30 | 60 | 40.8 | 12386 | 64.9 |
| Integrated | 30 | 78 | 86.3 | — | — |

[Trials](trials.json) · [Initial](initial.json) · [Baseline](before-workflow.json) · [Integrated](after-workflow.json). Six destinations × five widths per variant. Each client task navigated to one view and opened a disclosure. The product checks used the milestone revision, discussion history, agreement comparison, PR dialog, escrow and home ledger details. Escape closed the dialog. Mobile menu openings are counted. The separate selector change, keyboard presses and setup are excluded. No dead ends on the final scripted path. B's shortcut does not reduce the counted path, which always takes the global nav. All 120 final concept pairs changed visible content with zero captured page errors, axe violations or page overflow. The initial center-point test missed C's nested label. See [round three](../debates/round-3.md).

The single-document previews reveal details on local files. Next uses a real bundle with intercepted synthetic API projections. Full contributor editing runs against a separate local FastAPI fixture. Browser automation times are sensitive to concurrent load. The integrated path averaged 2.6 ms more than baseline. No demonstrated task speed improvement. The same skeleton, typography and consistent labels were visually checked across sizes. No pixel similarity or human preference percentage is inferred.

## Eight comprehension probes

| Prompt | Expected answer in the Northstar study | Check in the integrated app |
|---|---|---|
| What next? | Inspect PR 42 against Delivery | Brief routes to submissions or delivery records |
| Active version? | v2. The v3 change is a proposal | Switch v1 and v2 in comparison. Active v2 must remain |
| What was verified? | GitHub source mapping | Proof separates source, record integrity and human quality |
| Was work accepted? | The submitted share awaits a decision | Confirm on the share. The PR alone cannot answer this |
| Allocation? | 3 funded, 1.2 paid, 1.5 submitted and 0.3 disputed | Read six decimal amounts and inspect each payee |
| Outstanding? | 1.8 includes 0.3 in dispute | Amount and subset stay in the same statement |
| Why disputed? | Client reports a missing export column. Contributor cites the request | No cause inferred when only a hash is available |
| Human authority? | Every party signs terms. Client reviews acceptance and resolver has limited powers | No AI release. Preparation failure and role exclusions tested separately |

Jury walked the study answers using visible evidence. Missing or ambiguous signals drove the recorded criticisms. A delays access to documents. B needed attributed claims. C delays the operational action and D delays the mobile balance. These are simulated readings, not participant success rates.

## Production assets and timing

[Before](before.json) · [After](after.json). Local Chrome, one new browser context per width, production Next server, intercepted unauthenticated API, reduced motion. Resource Timing sums JS and CSS responses, excluding fonts, headers and HTML. Encoded body bytes 330,291 → 235,153 (−28.8%). Decoded JS 894,795 → 772,512. Decoded CSS 416,676 → 45,953. Top-level static chunk inventory 1,424,065 → 931,059 (−34.6%). The isolated Astryx styles alone measured 397,038 raw bytes, which explains much of the earlier rise. Tree changes and the new UI also affect the result.

| Width | FCP ms old → new | LCP ms old → new | Observed CLS old → new |
|---|---|---|---|
| 1440 | 624 → 456 | 752 → 528 | 0.00000 → 0 |
| 1024 | 88 → 52 | 264 → 188 | 0.00700 → 0 |
| 768 | 88 → 44 | 264 → 148 | 0.00025 → 0 |
| 390 | 76 → 48 | 184 → 156 | 0.03726 → 0 |
| 320 | 72 → 60 | 188 → 156 | 0.00058 → 0 |

These are short lab observations through font readiness plus 900 ms, one load per width, in order. Cold-start effects and background load vary. Layout-shift entries without recent input are summed over the window. No field Web Vitals, INP, or statistical latency claim.
