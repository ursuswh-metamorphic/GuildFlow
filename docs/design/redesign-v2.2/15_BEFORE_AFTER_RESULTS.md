# Workflow results

Compare [14a5d2d](benchmarks/base-build.txt) with [V2.2](benchmarks/after-build.txt). Seven widths per task, one observation per width. See [summary](benchmarks/summary.json).

| Goal | Total actions | Median count | Median peak scroll px | Median automated ms | Median per action ms |
|---|---:|---:|---:|---:|---:|
| Record and check decision | 49 → 49 | 7 → 7 | 2231 → 2021 | 329 → 227 | 30 → 23 |
| Clarify from source | 21 → 14 | 3 → 2 | 2525 → 1057 | 144 → 144 | 24 → 27.5 |
| Find changed deadline | 14 → 7 | 2 → 1 | 612 → 751 | 124 → 105 | 28 → 33 |
| All 21 focus tasks | 84 → 70 | 3 → 2 | 1413 → 1013 | 159 → 144 | 27 → 27 |

All 21 tasks completed on each version, zero unexpected failures. Median actions fell by 33.3% and total actions fell by 16.7%. The choice of task set matters. The 42 read tasks retained 84 clicks on both versions. Median read automation was 100.5 → 56.5 ms. Across all 63 cases the median remained 2 → 2 and the total fell from 168 to 154.

The measured draft ends before posting. The date check requires both exact UTC values to enter the viewport at least 95%. A single modified row opens directly. Its median peak scroll increased because the before and after information occupies more space. The decision case includes citation, input, rationale, record confirmation and transaction review. The fixture deliberately fails the RPC check. Recovering this state counts as completing the test. The test does not execute a payment.

Peak means the maximum observed document scroll Y from a reset inside each loaded section. It excludes internal scrolling, route setup and accumulated travel. The source assertion requires viewport intersection, not proof a person read the text. Per-action times include browser scheduling and may overlap for dialog acceptance. Automated times cannot predict human speed. A single fixture repeated across widths cannot estimate population error rates.

## Data selection

Use [fresh V2.1](benchmarks/base-fresh-stress-actions.json) and [fresh V2.2](benchmarks/after-stress-actions.json) for the quote and deadline. Keep the original [early stress results](benchmarks/base-stress-actions.json) for comparison only. Use [V2.1](benchmarks/base-actions.json) and [V2.2](benchmarks/after-actions.json) for resolution. Review [read rows before](benchmarks/base-workflow.json) and [after](benchmarks/after-workflow.json), plus the [before trace](screenshots/base/client.zip) and [after trace](screenshots/after/client.zip). The original 320 selection and intermediate rounds are excluded for the reasons in the audit and debate.
