# 10 · Authoritative matrix and execution status

Machine-readable [run registry](results/registry.json). An arm counts as executed only where a raw prediction and rescored metrics artifact are both present. Source commit d1dde03 freezes the initial data contract and runner, 61642ca stores the first Qwen comparison and compact runner. The subsequent validation lock commit contains the recovery path and selected configurations. Use Git history for exact revisions, not local timestamps. Each saved sequence includes ordered responses and per-call SHA-256 of the rendered prompt, input/output tokens and batch timings. Component artifacts use separate data and are excluded from ranking.

| Question | Implementation and treatment | Comparison boundary |
|---|---|---|
| A0–A3 | Historical adapter A0, RI-2 A2-B5, current, direct | Historical and matched comparisons are separate |
| B1 | select emits reversible intent hint | Same final JSON prompt and budget as direct, extra selection call |
| B2/B3 | flatref adds reference hint, staged operation code in gate | Partial mechanisms, no claim of literal full Claimify |
| B4 | Alternate outputs compared on frozen examples | No completed multi-candidate neural verifier |
| C1/C2 | span and selective on identical predictions | Lexical validation, no entailment guarantee |
| C3/C4 | memory_eval plus first-party CPU proposition probe | Gold past and artificial paraphrases, not actual state retrieval in production |
| D1 | full runner available, separate scoring of full snapshots | No speedup claim without a completed D1 comparison |
| D2–D6 | reset, typed edits, owner and reference checks, constrained operation then validation | Only the operation logits are restricted in gate |
| E1–E7 | [32-case diagnostic](analysis/MEMORY_REVIEW.md) and [contrast](analysis/contrast.json) | Separate learned and deterministic controls |
| Hybrids | compact, flat, flatdemo, flatref, gate | Match Qwen model, content schema and final budget when possible |

## Sequence

0. Re-score immutable RI-2 records, check new label consistency and oracle.
1. Compare direct with current and select. Examine raw outputs before committing to more stages.
2. Replace verbose objects by arrays with reversible codes, compare demonstrations and first-digit restriction.
3. Test whether exactly six scalar fields can be grouped without any semantic repair. Deliberately reject wrong length, wrong type and unknown operations.
4. Compare retrieved demonstrations and a disambiguation hint on the same parser. Measure removal of lexical checks and selective carryover by replay.
5. Compare compact and gated on validation against the original direct baseline. No test metrics inform ranking.
6. Freeze using the rule in 08. Evaluate only selected model and comparison on the new test plus deterministic controls. Record bootstrap differences and pair influence where available.

A shell command that also reported a trailing quote after the first gate download was affected by editing the launcher during an open loop. All 33 records were checked by re-decoding the saved output and replaying the reducer. Subsequent launcher syntax was verified via bash -n. No corrupted or partial predictions enter selection.
