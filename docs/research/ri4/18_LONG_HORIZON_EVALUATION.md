# 18 · Conditional long-horizon retrieval

**Decision.** Retain active IDs, original owner and per-ID revision position in the research reference. Test flat retrieval first. A graph can implement these joins but this study gives no evidence that the graph *representation* is necessary. No test data, model calls or production inputs.

## Mechanisms and prior evidence

[LongMemEval §5](https://arxiv.org/html/2410.10813v2) separates value granularity, fact expansion of index keys, temporal filtering and reading on 500 memory questions. Its [MIT code](https://github.com/xiaowu0162/LongMemEval) does not imply permission for other datasets. Adapt granularity and history expansion with observed turn indices only. No inferred wall time. [RefPyDST](https://aclanthology.org/2023.findings-acl.344/) uses state references and diverse demonstrations on MultiWOZ. [RI3](../ri3/analysis/MEMORY_REVIEW.md) already exercised the [MIT selector](https://github.com/jlab-nlp/RefPyDST) with no gain over 20/20 under privileged retrieval and then exposed wrong-owner substitutions. Reuse the reference idea and test its limitation. Neither upstream benchmark nor neural model was reproduced here.

## Study

Run python -B memory/rank.py from RI4. Standard library. [Every ranking and aggregate](memory/results.json) uses frozen dev/val, replaying **gold** previous events through the RI3 tracker. The current query supplies only text and speaker except for oracleOwner. Gold target presence determines inclusion for scoring. History links connect each active ID to its creation, edits and stances. Full linked history includes every such message and ignores unrelated turns by construction. These privileges make this easier than searching unparsed text. At most two candidates were live. Just 12/19 dev and 10/20 val queries had more than one. This was exploratory with dev and validation text visible. No method was sent to the locked test by this probe.

Rank descending by query token intersection, recency and ID. Summary uses action/object. Flat adds condition. Latest uses most recent linked index instead of creation. Version also adds all linked text. Owner adds a lexical edit trigger restricting eligibility to the speaker, oracleOwner instead uses the true edit class. Poisoned reverses the list of owners and missing drops the first active ID. Neither stress models a measured model error distribution. Recent uses the last three turns with links. All arms abstain on which or nào. Reciprocal rank is zero for missing targets.

| Memory | Dev hits@1 / @2 / MRR (19) | Validation hits@1 / @2 / MRR (20) |
|---|---|---|
| Recent | 14 / 15 / .763 | 18 / 19 / .925 |
| Full linked history | 16 / 19 / .921 | 19 / 20 / .975 |
| Summary | 14 / 19 / .868 | 19 / 20 / .975 |
| Flat | 16 / 19 / .921 | 20 / 20 / 1 |
| Latest | 17 / 19 / .947 | 19 / 20 / .975 |
| Version | 16 / 19 / .921 | 19 / 20 / .975 |
| Owner | 17 / 19 / .947 | 20 / 20 / 1 |
| OracleOwner | 17 / 19 / .947 | 20 / 20 / 1 |
| Poisoned | 12 / 14 / .684 | 16 / 16 / .800 |
| Missing | 6 / 6 / .316 | 8 / 8 / .400 |

Flat identified 15/15 cross-speaker targets versus owner 14/15. Owner abstained on 5/5 clarification questions with no spurious abstentions on 39 positive queries. These explicit cues are easy shortcuts. Reference recall is conditional on a reference task, not speech act recognition or authorization.

## Length control

Using [padded](data/validate.py) on the same 12 projects, evaluate the last reference after inserting observations before it. The 48 probes correspond to twelve independent project IDs. No new distractor requirements compete for ranking.

| Final top-1 hits of 12 | 8 | 16 | 32 | 64 |
|---|---:|---:|---:|---:|
| Recent | 2 | 0 | 0 | 0 |
| Full linked history | 9 | 9 | 9 | 9 |
| Summary | 9 | 9 | 9 | 9 |
| Flat | 10 | 10 | 10 | 10 |
| Version | 9 | 9 | 9 | 9 |
| Owner | 11 | 11 | 11 | 11 |
| Poisoned | 8 | 8 | 8 | 8 |

The short window evicts earlier links. Persistent variants are invariant by design because idle turns add no links. This says nothing about free-running JGA, LLM attention or recovery from wrong prior updates. Full linked history stores O(linked text) while flat retains O(active item text). Future comparison should inject plausible, overlapping proposals and measure reader errors with the same retrieval limit.

## Independent challenge

Run python -B memory/substitutions.py. [Seven synthetic probes](memory/substitutions.json) added after observing rankings. Two users attempt to change one another's requests and one points ambiguously. Owner filtering redirects both explicit foreign targets to unrelated eligible IDs. Requiring flat and owner to agree abstains on 3/3, versus 0/3 for owner alone. Both get only 3/4 positive controls, missing the first ordinal. This tiny fixture favors disagreement detection by construction. Do not infer calibration. Check scope separately from referent and ask for clarification on conflict. Never rewrite a reference to make an edit eligible.

Ruff check and format passed after import and literal cleanup. Replaying rank.py after cleanup produced a byte-identical JSON report.

## Encoding qualification and planned model contrast

The archived padding helper contains mojibake in the Vietnamese filler and degree sign. Its deterministic controls still establish eviction of earlier links by synthetic noise. They are not a clean test of Vietnamese fluency. We leave the frozen variants untouched. A separate [GPU probe](delay.py) uses ASCII office temperature fillers in every language, not the original padding. Intervention units are the final edit of each development project under an identical saved B2 predicted state. No labels leave the evaluator. Treat all injected observations as known idle. Generate only the last message after padding to 8, 16, 32 and 64 turns. Five views include full history, top-two lexical, top-two linked, origin only and no earlier messages. Reuse exactly identical whole batches within a length. The effort tests context visibility with a predicted prefix, not full free-running performance on the distractors. It cannot pass the stability gate. This diagnostic does not participate in method selection.

## Measured delayed-turn result

[Saved calls](runs/delay.json) and [replay](results/delay.json). Every combination of 8, 16, 32 and 64 turns with full, lexical, linked, origin-only or no history had 0/6 correct terminal events, 0/6 exact final states and 0/6 correct targets. Exactly 3/6 needed IDs existed in the B2 predicted prefix. Of the 96 newly generated arrays, 94 began with the ADD code and two with an object. None produced an accepted edit. The four origin-only batches were identical to the linked batches and reused exactly. No evidence of a causal length effect or a graph advantage. A floor at length eight makes this task unsuitable for measuring incremental decay. Test final edits first with clean candidate creation and an independently validated operation classifier on fresh projects.
