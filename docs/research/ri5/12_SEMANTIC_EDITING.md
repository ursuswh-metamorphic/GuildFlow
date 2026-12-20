# Semantic editing · D1

[Protocol](editing/protocol.md) · [CPU runner](editing/probe.py) · [Raw transitions](editing/results.json) · [Counterexamples](editing/test_edit.py). Python 3.12 from editing, run python -B probe.py then python -B -m unittest discover. Read one case as target, stale target condition bit, stale other condition bit, generated corruption bit, fault. Each result stores commit flag, records and prior dissent. Synthetic, no model requests.

## Research lineage

[SOM-DST](https://aclanthology.org/2020.acl-main.53/) predicts operations before generating changed slot values. Here the operation and pointer are given. [RefPyDST](https://aclanthology.org/2023.findings-acl.344/) motivates references to preexisting state, [FnCTOD](https://aclanthology.org/2024.acl-long.471/) typed service arguments, and [Granular Change Accuracy](https://aclanthology.org/2024.lrec-main.699/) separating changes from inherited errors. These are deterministic concept adaptations. No generated Python, tool execution, learned retriever, MultiWOZ run, original GCA score or model reproduction. Prior pins, licenses, dataset limits and evaluator component runs are in [RI3](../ri3/02_DEEP_PAPER_ANALYSIS.md) and [RI2](../ri2/REPRODUCTION.md). D1 extends the [RI4 edit grid](../ri4/08_SEMANTIC_EDITING_METHOD.md) by independently crossing prior corruption with regeneration noise and carrying a revision-bound objection.

## Results

| Delivery | Clean exact /4 | Dirty repaired /12 | Changed other /16 | Unsafe /112 | Lost dissent /128 |
|---|---:|---:|---:|---:|---:|
| Unchecked reset |0|0|12|112|128|
| Checked snapshot |2|6|12|0|0|
| Checked row |2|2|0|0|0|
| Checked patch |4|0|0|0|0|

All four set the intended day on 16/16 positives. Exact requires the full expected records plus original dissent. Changing the unrelated record includes repairing stale content. Of 12 snapshot changes, 4 repair a stale condition and 8 write empty text. Snapshot gets unearned access to clean unmentioned content in half the cells. Thus its aggregate lead reflects the injected oracle. A patch preserves the incoming state even when that state is wrong. Reject automatic repair of stale obligations and request separate source reconciliation.

Removing revision, explicit prior value or actor checks independently admitted 16/112 each. Removing source and substantive-difference validation admitted 64/112, spanning incorrect value, identical replacement, unsupported and ambiguous text. These are repeated interventions with fixed frequencies and literal English source grammar. No claim of realistic prevalence or semantic entailment. Revisions and prior values checked on the target cannot ensure condition freshness. The fixture grants a reliable speaker and target, which hides retrieval errors.

A separate post-run regression deliberately switches the owner field inside a valid generated body. Row and snapshot accept that unsupported change even with all four guards. A patch writes only deadline and revision. Preserve old objections as history on their original revisions. Never infer current assent or enact changes from these experiments. Further tests should corrupt identity, prior references and evidence independently, including negative assertions that quote a valid edit.
