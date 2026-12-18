# Locked results on six fresh projects

The validation winner was B1. Only B0 and B1 were eligible under [the lock](test-lock.json) committed at 958945d. Results below are from [test scores](results/test.json). Test labels remain private to local evaluation. All 34 turns counted per arm. Selection rank reversed. There is no RI-4 improvement established on both validation and test.

| Measure | B1 Compact | B0 six examples |
|---|---:|---:|
| Exact items matched / predicted / labeled | 2 / 4 / 20 | 3 / 7 / 20 |
| Precision, recall | .500, .100 | .429, .150 |
| Exact F1 | .16667 | .22222 |
| Delta F1 | .17778 | .30435 |
| JGA | 1/34 | 4/34 |
| JGA on active messages | 0/29 | 2/29 |
| Structurally and lexically valid | 14/34 | 15/34 |
| Conditions | 0/15 | 3/15 |
| Exact corrections | 0/9 | 0/9 |
| Correct references | 0/20 | 3/20 |
| Correct across speakers | 0/8 | 2/8 |
| Already correct unrelated entries preserved | 0/2 | 5/6 |
| State recovered after error | 0/27 | 0/24 |
| Insertions or edits on idle turns | 0/5 | 1/5 |

The decisive failure precedes many reference requests. Only 3/20 expected target keys were live under B1 and 6/20 under B0, before checking identity or term correctness. No ranker operating exclusively over those maps could recover all targets. Neither system produced a single exact correction. A clarification hit on both ambiguous turns does not certify robust abstention. The mixed-language projects had zero exact item F1 and zero JGA for both systems. English B0 F1 .364 vs B1 .250. Vietnamese .286 vs .250. There are only two projects per language. See [field, logic, language and counting details](results/diagnostics.md).

[Paired resampling](results/paired.json), B1 minus B0, 2,000 draws of six project IDs with replacement. Observed exact F1 difference −.05555, percentile range [−.42089, .22222]. JGA difference −.08824 [−.26471, 0]. Delta difference −.12657 [−.275, −.00583]. Descriptive only. The last range favors B0 in this small sample. No adjustment for many contrasts, same author, provisional labels and little domain replication. Do not extrapolate. No comparison against graph or router arms on test was authorized by the frozen selector.

[Label sensitivity](results/registry.json) identifies three holdout UPDATE labels affected by recursive AND carryover and four differing snapshots. Neither arm's four selection metrics changed under the alternate reading. Adjudication is still needed. No tuning, substitution or new test methods after observing this result.
