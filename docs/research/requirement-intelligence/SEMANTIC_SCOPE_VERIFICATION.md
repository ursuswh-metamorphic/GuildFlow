# Independent scope verification

The annotation separates request grounding, support, prohibition, exclusion, condition, exception, interpretability, clarification and authority. A tuple of these dimensions preserves disagreement better than overwriting a single label. No schema migration. The operational five-way mapping is in the [guide](ANNOTATION_GUIDELINES.md). An absence of evidence after retrieval is not affirmative evidence of exclusion.

## Three local controls, same extracted inventory

[Validation outputs, exact sets, per-class results and confusion](runs/validation-methods.json). The 24 expected actions produced 25 candidates. Overlap predicts IN_SCOPE when one clause contains all words, including explicit prohibitions. Seven of 15 positives were wrong. Literal polarity checks check full text and recognized prefixes or passive suffixes, otherwise predict insufficient. They recovered 15/24 joint outcomes, macro-F1 .514, with seven correct positives from 12 expected. No ambiguous item was recognized. Of eleven insufficient predictions only one was correct. These are lexical probes. No independent entailment prediction.

Selective verification holds unmatched units and overlapping limitations. It issued 12/25, all 12 correct, and held 13, including nine aligned units requiring no clarification by the draft labels. Its macro-F1 fell to .451 because abstentions remain misses. Development issued 41/72, 40 correct, and held 31. These favorable selective results broke under [targeted counterexamples](ERROR_ANALYSIS.md). No automatic approval.

## Live scope stages

See [sanitized observations](runs/live.json) and [recalculation](runs/live-score.json). Four cases, five expected actions. SV0 direct, SV1 real collective workflow on one case, SV2 full, SV3 overlap top three, SV4 evidence selection then inference, SV5 fresh audit with no prior conclusions. SV6 local selective checks were studied independently. No new verifier in the product. The live sparse ranker counts unique shared words, distinct from offline ER1 cosine.

* Citation integrity passed for observed model IDs and source coordinates. Valid handles can select the wrong material. Among the two exactly matched units per arm, direct, full and audit each cited 3/3 relevant clause IDs. Sparse and evidence-first each cited 3/4. Unmatched candidates cannot be credited. No independent semantic entailment scores exist.
* SHOP03 is an explicit request excluded by signed language. All calls that rated its grounding called it unsupported. Direct and sparse recovered OUT_OF_SCOPE. Full and recheck conflated the exclusion with a prohibition despite citing the right clause. This is a reasoning failure with available evidence.
* SHOP02 needed two joint conditions. Direct and full recovered the scope and clauses. Sparse and evidence-first also cited an audit logging rule outside the annotated eligibility conditions and changed the verdict. Inspect S6 alongside S4 and S5. No causal claim about a single clause from one sample.
* The full and audit verdict labels agreed on every supplied unit. They shared the same backbone and incorrect boundaries. The separate inventory also repeated both erroneous boundaries. All verdicts had review=true. Strict joint credit is zero in all live arms, even when the raw class matches. This conservative convention can penalize a well-justified request for clarification. Raw label metrics remain separate.

No veto or verification output creates consent. Fields for signed coverage and authorization must never share one Boolean.
