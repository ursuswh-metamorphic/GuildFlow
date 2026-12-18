# Post-freeze annotation sensitivity · dev and validation

Agent G noticed a discrepancy. The dataset author rechecked every development and validation transition against [the written rule](../09_DATASET_SPECIFICATION.md) and RI-3 tracker independently of model outputs. This is a second check, not a human adjudication. Frozen JSONL files and tracker are unchanged. The audit command never loads the test key.

**Cause.** During manual annotation I let a single revised item default to SINGLE even when its source item belonged to an AND group. The single event contains only one replacement item, but revision arity and original logical grouping are distinct. RI-3 forbids creating AND on an ungrouped UPDATE. It permits dropping AND from a previously grouped entry. Validity checks therefore accepted a label sequence that conflicts with the stronger RI-4 carry rule.

| Split | Updates | Immediate AND losses | Changes under recursive carry | Affected projects | Different snapshots |
|---|---:|---:|---:|---:|---:|
| dev | 8 | 3 | 3 | 2/6 | 3/34 |
| val | 8 | 1 | 2 | 1/6 | 4/34 |

On dev this affects c4c3e25c turns 4 and 5 and 2454126e turn 5, zero-based. On validation afa5ac5a turn 2 loses the group and turn 5 inherits that loss. The messages do not explicitly dissolve coordination. This audit focuses only on AND inheritance. It does not verify every semantic choice.

## Sensitivity, excluded from ranking

Run python -B data/policy_audit.py from RI-4. The command passed both SHA checks, replays, deep-copy nonmutation checks and idempotence checks. Ruff lint passed. Both the frozen and alternate trajectory must pass RI-3 validation. The script copies prior AND on UPDATE in a separate in-memory view. Keep every prediction fixed and rescore the exact same output stream against each interpretation. Do not change inference context, examples, labels, architecture ranking or promotion thresholds after observing any result. For a complete archived run, call sensitivity(docs, run) with ordered labeled documents and raw run. For sealed evaluation this belongs exclusively inside the post-lock scorer.

A diagnostic predictor emitting all frozen labels achieves 1 on all four metrics by construction. Against the alternate interpretation that same sequence scores as follows.

| Split | Item F1 | Delta F1 | JGA | Exact correction |
|---|---:|---:|---:|---:|
| dev | .85714 | .90323 | .91176 | .70000 |
| val | .90476 | .93548 | .88235 | .81818 |

These are disagreements between labeling conventions, not model scores. A correct copy operation can be penalized under v1. Describe comparisons as fragile wherever rankings depend on the interpretation. Do not pick the more flattering metric. For v2 require explicit group identity, a separate group dissolution operation, and a regression assertion that a single member update carries group metadata. Recollect fresh projects with blinded bilingual reviewers before any promotion.

## Separate encoding caveat

A UTF-8 Python probe using ascii on the generated padding verified mojibake in the Vietnamese observation phrase and the degree symbol. This affects the auxiliary temperature distractors only. Treat long-horizon results using this generator as synthetic noisy interference, with encoding artifacts increasing alongside length. Do not infer clean language performance. Keep the frozen generator intact. For a newly registered sensitivity study compare corrected Unicode and noise-matched variants at identical turn positions.
