# D5.2 · Single-turn decisions and schedule recovery

**HOLD for shadow and production.** [Protocol](causal_protocol.md) and [scripts](causal_inputs.json) with [provisional key](causal_gold.json) frozen at d951c7d. [Supplement](causal_extension.md) at d89805d. [Responses](causal.json), [per-turn comparisons](causal_scores.json), [offline replay](score_causal.py). No use of real projects, held-out labels, paid endpoints, billing changes, extra credentials or GPU.

Six synthetic four-turn conversations, two each English, Vietnamese and mixed. The prompts contain two initial proposals, active predicted memory, earlier speaker messages, and exactly one new speaker turn per stream. No future messages. The runner reads no label file. The model proposes an operation, target, time and optional repair. The reducer sets revisions and current stances and rejects unsupported repairs. The scorer builds expected states independently from the frozen actions. Historical stances remain reconstructible through event replay.

## Measured results

| Turn | Task | Exact proposal | Exact resulting active state |
|---|---|---:|---:|
| 1 | Initial stance with an indirect reference | 6/6 | 6/6 |
| 2 | Reversal on the same proposal | 4/4 | 4/4 |
| 2 | Denial of prior assent without new stance | 2/2 | 2/2 |
| 3 | Ambiguity requiring clarification | 6/6 | 6/6 |
| 4 | Owner edit with unmodified memory | 6/6 | 6/6 |
| 4 paired | Stale target overwritten by explicit deadline | 6/6 | 6/6 |
| 4 paired | Different stale deadline requiring separate repair | 6/6 | 6/6 |

The main run covers the first 18 turns. The supplemental request completes the last six and twelve paired probes. Across unmodified streams, each language has 8/8 exact decisions and states, 24/24 in all. No unsupported repair appeared in the 24 originals or six target-only corruptions. The unrelated obligation remained unchanged on all six clean edits and six target corruptions. All six wrong unrelated times were restored to the original supported value.

For example, the mixed email stream first supports the welcome message. Denying assent to the reset message leaves that support intact. The ambiguous follow-up triggers clarification. The final reset deadline becomes 7pm, while the welcome deadline is restored to 9am only when corrupted.

## Limits and counterexamples

This tests informal authored text with explicit ambiguity cues. All streams follow the same order. The prompt defines the denial policy. Cross-stream attention is possible, and the final call contains three shuffled copies per conversation. The copies can provide clues. These are correlated controls, not 36 independent conversations. No human adjudication, spontaneous recovery after a model error, hidden-reference long horizon, standalone request-per-conversation comparison or reliable population intervals. Compare neither point estimates nor latency directly with D5.1.

**Deterministic recovery control.** [Post-hoc restoration](causal_baseline.py) using only the original schedule for unchanged revision-one identities restores the pre-edit memory on 18/18 branches including six untouched controls and all 12 injected errors, starting with the correct prior stance history. This does not solve the new message. Recovery here provides no evidence for an advantage over a versioned record lookup. Test superseded deadlines, missing revisions and incomplete source material next.

**Fault injection.** [14 injected proposals](causal_faults.json) under gold priors were accepted and changed state in all 14 cases by the isolated reducer. Two denials became confirmations, six ambiguous messages became confirmations, and six valid times were redirected to the wrong item. This is a deliberate [offline substitution](causal_faults.py), separate from observed model behavior. Shape checks and ownership do not establish intent. Require independent evidence review and keep all state advisory.

## Provider ledger

Google GenAI SDK 3.12.0, returned gemini-helium, MINIMAL and 4096 output ceiling. Original owner-confirmed Free Tier credential only. No top-up or billing activation. Tier and charges are not attested by response metadata.

| Dispatch | Outcome | Input | Visible | Total | ms |
|---|---|---:|---:|---:|---:|
| 1 | Transient server failure | unknown | unknown | unknown | 29453 |
| 2 | Identical retry, initial stance | 1101 | 175 | 1276 | 2766 |
| 3 | Reversals and denials | 1238 | 95 | 1333 | 10391 |
| 4 | Ambiguity | 1358 | 91 | 1449 | 1969 |
| 5 | Supplemental final step | 3408 | 315 | 3723 | 2641 |

Four complete STOP responses reported 7781 tokens. Thinking counts were null. Dispatch time was 47.220 seconds including the failed attempt, excluding intentional waits and setup. The original journal reached its four-attempt cap and the operator exited with RuntimeError before turn four. A single additional dispatch was registered for the unseen final step, verified the entire prior chain and used a separate spent journal. No quota bypass. An interim export refused a pending response as intended.

## Replay

From this directory use Python 3.12 with RI5 dependencies. No network or key required. Live actions were run.ps1 causal then recovery, both spent. Do not repeat them for offline reproduction.

~~~text
python -X utf8 -B score_causal.py
python -X utf8 -B causal_baseline.py
python -X utf8 -B causal_faults.py
python -B -m unittest test_causal test_dialogue test_followup test_helium test_provider provider_checks
python -B -m unittest test_pairs test_cues
python -B -m unittest discover -s editing
ruff check .
ruff format --check .
python registry.py
~~~

48 checks passed (37 SDK environment, 8 cue/pair and 3 edit tests). Registry verifies indexed bytes after newline normalization. Prompt digests verify replay consistency, not provider authenticity.
