# Component ledger

These are local mechanism probes. Read the linked raw rows before comparing results across tasks.

| Failure | Control | Change and observation | Decision |
|---|---|---|---|
| Compound loss | [24 in-grammar turns](atoms/results.json) | Exact atom F1 .0952 whole → .4138 naive split → .6923 typed → .7692 shared modifier → 1 local scope. Six new stresses reduce local to .3529. | Keep representation. Do not generalize parser. |
| Wrong referent | [Gold-prefix ranking](memory/results.json) | Flat 16/19 dev, 20/20 val. Owner 17/19 and 20/20. Poisoned 12/19 and 16/20. | A good retrieval ceiling does not assure correct interpretation. |
| Authority mistaken for reference | [7 substitutions](memory/substitutions.json) | Owner alone redirected two foreign targets. Requiring rank agreement abstained on 3/3 negatives but missed one positive. | Separate scope and target. |
| Projection vs time | [40 graph cells](graph/measurements.json) | Versioned join and event projection 4/4 clean, both 2/4 with wrong dependency. Current-only 2/4 clean. | Preserve history. No graph store justified on this fixture. |
| Regeneration error | [224 edit rows](edit/grid.json) | Guarded item and patch 5/8, guarded snapshot 4/8. Same faults repeated across lengths. | Retain CAS and old-value guard for future experiments. |
| Partial update | [G's probe](alternative/probe.json) | With correct prior, owner plus action resolved 8/8 UPDATE targets but 5/8 exact. One false edit. | Test predicted state before accepting. |
| Meaning vs validity | [39 attacks and controls](security/results.json) | Trusted context blocks 9/9 scope and replay faults. Reconstruction still accepts 3/15 meaning errors and rejects 3/8 benign cases. | Bind scope, retain human interpretation. |

### Deliberate perturbation after independent review

[Six H5 counterexamples and controls](independent/check.py) include a repeated value deleting a live objection. [Follow-up](invariants.py) requires a substantive change, rejects polarity changes and narrows removals. Three hostile cases rejected, two benign accepted and a valid negation sent to review. The small grid was built around the discovered failure. A false stance, semantically incorrect new value or wrong same-owner target can still pass. This guard is a diagnostic only. Frozen model results retain their original failures.
