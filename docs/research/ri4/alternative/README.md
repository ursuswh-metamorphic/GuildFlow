# G · Flat edit pointer as a competing hybrid

Run `python -B alternative/probe.py` from RI4. [Trace](probe.json) includes the dev digest and every proposal. This exploratory CPU control saw the development examples before implementation. It receives ground truth **previous** state at each turn, never the current label or future turns. It emits sparse proposals for UPDATE in effect, materialized as a complete item for the frozen RI3 reducer. No live action, graph, model inference, test or validation data. It does not handle other intents and cannot compete on full dialogue scores.

Use [selective writes](../08_SEMANTIC_EDITING_METHOD.md) with a within-speaker pointer inspired by [reference selection](../../ri3/04_RESEARCH_COMPONENT_MAPPING.md). Scan the speaker's live entries. If more than one matches, compare action and object words with inflection prefixes and abstain on ties. Carry untouched fields, extract literal qualifier tails, modal markers, exception clearing or a single numeric substitution, then check against RI3 validity. All three arms use the same payload code. Recent picks the last inserted active ID, not the most recently edited item.

| Pointer | Right target /8 | Valid on UPDATE /8 | Exact UPDATE /8 | False edits /26 other turns |
|---|---:|---:|---:|---:|
| Recent | 5 | 6 | 3 | 0 |
| Unique owner only | 6 | 6 | 5 | 1 |
| Owner plus action | 8 | 8 | 5 | 1 |

**Critical scoring issue.** In dev projects c4c3e25c (turns 4 and 5) and 2454126e (turn 5), zero-based, UPDATE labels switch AND to SINGLE although [09](../09_DATASET_SPECIFICATION.md) specifies carryover. B0 explicitly instructs preserving AND and B2 inherits AND on omitted fields. The frozen scores above stand. A post-hoc counterfactual enforcing coordination carryover in labels alone would give 5, 6 and 8 exact edits respectively. This quantifies scoring sensitivity only. Have an independent reviewer resolve whether logic describes the original group or the latest utterance before the next freeze.

**Counterexample.** On 5ad0f65d turn 4 both owner-based variants misread a replacement as a deadline patch. The old action survived despite changing the duty. The trusted owner and literal deadline were both correct. A separate operation decision remains necessary. Neither lexical validity nor improved targeting guarantees a correct edit.

**Hybrid proposal.** Keep B2's intent decision and one generation. Compare identical compact edit prompts with either an empty hint or a tentative owner-and-action pointer and candidate field spans. Require the decoder to choose the operation independently, abstain on disagreement, never force the proposed ID. Cross-party stances must retain other owners as options. Cross the hint with B3 flat history and H2 revision-ranked history under fixed top-two retrieval, shared six examples, ceiling and batch size. Compare accepted wrong edits, strict edits and later survival. Include changing quantities with unchanged units, replacing a duty under a new deadline, and two same-owner entries sharing verbs. This GPU ablation is proposed, not run here.

The pointer scans O(L × W × T) word comparisons per turn with L live items, W words per item and T turn words. It needs no prior messages beyond the live map. H2 still scans the history and sends every live entry. Its edge weights affect previous message selection only, so an H2 gain could reflect speaker weights rather than graph storage. Compare H2 to a flat table storing the same origin and latest revision columns before adopting a graph. Retain this alternative as a falsification control, not a fallback for autonomous edits.
