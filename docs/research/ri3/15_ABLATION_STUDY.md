# 15 · Single changes and limitations

All rates derive from [the 33-turn screen](results/dev.md). Same model, NF4 precision, turn order and greedy settings. Differences are descriptive with only six development scenarios. Some interventions alter the following predicted state. Replay variants instead hold the emitted event stream fixed.

| Change | Item F1 effect | JGA effect | Interpretation |
|---|---:|---:|---|
| direct → select | 0 | 0 | An unconstrained hint is insufficient |
| compact → zero | −.400 | −.182 | Removing four examples degrades slot formation |
| compact → gate | +.171 | +.091 | Restricting op and regenerating arguments jointly changes cost and accuracy |
| compact → flat | −.052 | 0 | Accepts unsupported terms too |
| flat → flatdemo | +.152 | 0 | Retrieved demonstrations improve items only |
| flat → flatref | +.052 | 0 | Delta F1 falls from .458 to .417 despite slot gains |
| gate → same proposals with reset | — | −.182 | Removing carryover loses independent entries |
| gate → same proposals without field checks | 0 | 0 | Retain for known invented-term attacks |

Repeated arrays share the same causal prefix. Timing is a single warm or cold observation per system, no randomized order. The current-only arm lacks the ID inventory, so reduced target performance does not isolate prompt style. Removing the owner mask cost six of twenty target hits on the separate retrieval diagnostic. Adding diverse selection did not increase top-two recall. Synthetic perturbations in [review](analysis/review.md) demonstrate that reversing source-order atoms can preserve event equivalence but break later positional IDs.

Decomposition and argument grouping are not independently randomized in the neural runs. No completed neural decomposition-only, full-state, learned entailment, standalone dependency or grammar-wide decoding comparison is available. The two schema mutation experiments and oracle reducer answer narrower correctness questions.
