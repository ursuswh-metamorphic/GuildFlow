# 20 · HOLD

RI-3 has no production integration path. Retain the [locked reference](19_FINAL_METHOD.md) for offline work only. The following assessment uses [all test turns](results/test.md).

| Gate | Outcome |
|---|---|
| Independent semantic F1 ≥ .85 | Unresolved. Exact item F1 .36735 with provisional synthetic labels cannot certify this gate. |
| Free-running JGA ≥ .80 | Fail, 33/94. Only 19/58 active turns had the exact resulting state. |
| Condition recall ≥ .95 | Fail, 3/10. A partial condition, a wrong referent and an omission can all fail this criterion. |
| Strong baselines | Limited. The direct parser has a severe validity problem. Historical adapters and one direct comparison do not establish a gain against a tuned external DST model. |
| Generalization | Insufficient. Three language groups, seven scenarios, shared author and no new human corpus. |
| Cost | Unresolved. Batched research timing does not establish interactive tail latency or a service budget. |
| Verified provenance | Fail. Text links do not guarantee meaning, attribution or freshness. |
| Ambiguity and disagreement | Fail. 10/10 exact CLARIFY, yet 4/36 wrong named targets and 0/8 exact corrections. |
| No unauthorized execution | Isolated harness only. No financial, agreement, voting or wallet capability. No assurance about a hypothetical connected deployment. |

## Exit criteria

Start a fresh round with blinded human annotation and disagreement adjudication. Keep the current test retired. First measure a copy-and-edit representation against a grammar-matched baseline. Oversample corrections, overlapping conditions, negation, long-range references and cross-speaker conflicts across multiple independent projects per language. Measure downstream effect of each edit rather than only terminal state. Inject unrelated response swaps and semantic corruptions, require scope and freshness binding, then have humans audit the evidence. Repeat under a specified latency budget. Require every original gate and explicit owner review before a separate integration proposal. No automatic signing, vote, payment or financial edit is permissible.
