# Independent review of the dev lock

Scope restricted to development. No validation outcomes, held-out examples, or live model access. Offline SHA-256 verification matched all 25 paths in val-lock.json. Recomputing score.assess over all twelve dev files and sorting by score.rank reproduced results/dev.json exactly. B0 and B1 are the mandatory controls. R1 and H1 are the two highest remaining configurations. This checks implementation consistency with the selected rule and does not authenticate the remote kernel independently.

## One-project sensitivity

The R1 advantage over B1 in exact corrections, matched items and JGA comes entirely from the second development dialogue (index 1). R1 adds two hits on each measure there, zero elsewhere. Omitting that project yields 6/28 exact states for both methods, exact correction zero for both, item F1 .20690 vs .25000, and delta F1 .42553 vs .47619. R1 now trails B1 on both F1 measures. This exploratory deletion is a sensitivity analysis only. Never rerank the methods by it. The existing paired bootstrap applied to six dev groups gives R1 minus B1 intervals of −.08080 to .25046 for item F1, 0 to .17647 for JGA and −.07540 to .18519 for delta. These are particularly vulnerable to selection bias because the router was designed after development inspection.

## Trace evidence

All 34 R1 generated strings equal their B1 counterparts, while 31/34 prompt hashes agree. The router intervened on seven turns in predicted state. Six had no decoded event and one yielded CONTEST. Six routed targets matched the annotated ID, but only two complete edits matched. Both correct edits concerned the same Vietnamese exception. All rows below use zero-based dialogue and turn indices. Prior stances are predicted tentative entries.

| Dialogue, turn | Routed outcome | Prior stance entries cleared |
|---|---|---:|
| 0,5 | Wrong target 4:0 in place of 0:0, mismatched action, object and condition | 0 |
| 1,3 | Correct exception replacement | 0 |
| 1,5 | Correct exception deletion | 0 |
| 2,3 | Correct ID but wrong object and condition | 1 CONFIRM |
| 2,4 | Duty replacement interpreted as UPDATE, retaining the wrong action and object | 0 |
| 4,4 | Correct ID but obsolete action and object carried forward | 1 CONTEST, 1 CONFIRM |
| 5,5 | Only logic differs under the frozen annotation, see [policy audit](../data/POLICY_AUDIT.md) | 0 |

An accepted UPDATE clears current stance entries even when the copied content is wrong. This is the inherited reducer's revision policy. It does not delete any real participant action and it does not imply consent. Keep an immutable prior revision with the objection, explicitly require re-review, and refuse automatic supersession on target or value uncertainty. The router's own changed-field check filters equal proposals, but the model fallback still admits the no-change counterexample in [preselection review](REVIEW.md).

## Reproduction

From RI4 run python -B score.py dev. Compare runs/dev-R1.json against runs/dev-B1.json on row and turn. Starting with an empty state per discussion, recompute engine.propose with owner_action on current predicted state, count only valid patches and compare complete event dictionaries to the frozen turn's op, target and items. Count prior stances on the addressed key immediately before applying the saved event with step. For the deletion contrast use the first two result rows, omit the group for data/dev.jsonl line two, then use evaluate.aggregate followed by evaluate.summarize on the remaining raw counts. Use evaluate.paired on the full six groups. These are descriptive comparisons, not evidence of an independently validated improvement.
