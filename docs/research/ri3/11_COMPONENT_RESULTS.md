# 11 · Component results

[Measured rates, language breakdown, counts and costs](results/dev.md). This screen uses six discussions, no human semantic scores. Illustrative measurements should guide further tests only.

**Intent.** In the verbose object condition, adding an intent call changed raw operation hits from 16 to 14 out of 33. Both systems had just one accepted event. The tentative hint did not fix target and format errors. The simpler reader ran in 94.56 s versus 134.93 s. Dropping history reduced raw hits to 13 and item F1 to zero. This manipulation removes the target inventory too.

**Representation.** Four synthetic demonstrations plus compact typed arrays raised accepted events to 18. Omitting these examples gave six accepted and no matched items. Restricting operation logits first and then requesting an array for non-idle events yielded six exact items and one unmatched among seven predicted. It still missed eight of fourteen expected items. Validity and operational safety differ from completeness.

**Evidence and state.** A literal check cannot infer whether a phrase is negated. [Source associations](results/links-dev-gate.json) record candidate field intervals and inherited source turns without claiming they support the resulting semantics. Gate had the same developer JGA with or without lexical checks. Reset reduced it from 11/33 to 5/33. These are fixed-proposal replays. No neural full-state recomputation comparison is claimed.

**Retrieval.** [Diagnostic ranking](analysis/MEMORY_REVIEW.md) improved from 10/20 with source turns to 16/20 with units and 20/20 with enriched units. Gold prior items, overlapping aliases and known edit flags advantage this test. The additional 4/4 failures and the cost of the attempted fix in [contrast.json](analysis/contrast.json) argue against autonomous targeting. The original RefPyDST diversity operator did not increase top-two recall. The learned gate was perfect on the initial 32 cases and failed all four counterexamples.

**Adversarial validation.** The complete field check let 46 syntactically valid semantic mutations corrupt a snapshot. See [security controls](17_SECURITY_EVALUATION.md). Neither a stronger classifier nor a successful route check eliminates this failure class.
