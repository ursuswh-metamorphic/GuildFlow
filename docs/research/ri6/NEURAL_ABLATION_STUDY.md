# Neural research cycles · causal diagnostics only

## 1. Does a decomposition pass preserve evidence?
The extraction researcher predicted that splitting would damage attribution. [RI-3 replay](NEURAL_EXTRACTION_EXPERIMENTS.md) confirms a conjunction can share a witness. Requiring disjoint units lost two correctly extracted duties. The lead tested an alternative using both the original utterance and candidate propositions with the same local neural reader. [Qwen evidence](neural_propositions.json) recovered some counts but not full intent. Separate [order intervention](order_scores.json) favored a single joint prediction. The samples differ. Neither result establishes that decomposition is generally harmful.

## 2. Which component limits state tracking?
The lead expected separate operation and reference heads to reduce the joint output space. The [matched comparison](MATCHED_BENCHMARK_RESULTS.md) falsifies a uniform benefit. The factorized probe scored .105 action F1 on long vs .162 joint and .128 vs .128 on fresh. Operation-first matched .296 on fresh but .128 on long. Factorization loses dependencies and sometimes predicts incompatible list lengths. No free-text generation or manually coded intent decisions.

The DST specialist proposed a more conservative label encoder. With perfect prior state and events, changing singleton priority alone did not help. Only 33/94 indirect turns round-tripped versus 159/159 explicit. The memory researcher compared context expansion with a recency rival. Each got 56/94 top one with eight unique wins per method. [Matched temporal experiment](TEMPORAL_SEMANTIC_MEMORY.md).

**Alternative tested.** [All-item ranking](neural_rank.py) gives every existing item a learned relevance score, with one frozen MiniLM vector per utterance and another for the previous and current texts together. The target for supervised training is positive for each referenced action item on original dev prefixes. Fixed 24-unit network, weighted binary loss. Structural features are identifier occurrence, creation order, active status, current actor positions, last speaker and recency. Neural features are similarities with the creation and last mention, using both query views. This is retrieval only. No hand-authored synonym, polarity or act detector.

| Available history | Feature ablation | First target @1 | @2 | Target present |
|---|---|---:|---:|---:|
| Gold | Structural diagnostic |35|51|94|
| Gold | Neural |52|63|94|
| Gold | Both |34|50|94|
| Operation-first predictions | Each of the three |9|12|12|

[Rank traces](neural_ranking.json) cover 94 indirect actions. Full prefixes in the oracle arm are diagnostic only. Prediction ranks are computed before that turn updates memory. Concatenating features reduced effectiveness, consistent with structural shortcuts in training. Item availability, not just sorting, is the dominant predicted-history limitation. No claim that the decoder used oracle ranks.

## 3. Can richer supervision resolve the problem?
The benchmark engineer predicted that matched vocabulary hides modality errors. The adversarial critic held one item active before every example. The joint head changed 11/12 negatives. Missing items masked similar hazards in long trajectories. [Full critique](INDEPENDENT_ADVERSARIAL_REVIEW.md). A discovered exact duplicate in Vietnamese turn 111 motivated a new 383-example baseline with the duplicate removed. This remains post hoc.

[Training intervention](neural_refine.py) added the 54 consumed E1 examples, then prefixed the speaker and trained a separate neural actionability head. Same 432 evaluation turns and same 12 probe pairs. Diverse training raised fresh F1 .128 to .551, long .162 to .185, and harmful long mutations from 9 to 19. Speaker prefixes gave .419 and .164 with 22 long harms. Requiring auxiliary action probability ≥.8 reduced diverse long harms to 16 and F1 to .175. It still allowed ten of twelve critic negatives. Neither an extra lexical filter nor a larger feature vector is justified.

## 4. Can a different verifier reject shared errors?
The verification researcher challenged self-agreement with an independent cross-encoder. [Archive overlap](HYBRID_NEURAL_SYMBOLIC_ARCHITECTURES.md) shows a loss of three correct edits under conjunction. The lead then ran the same local NLI model on the critic's actual joint-head predictions. [Cross-check](neural_crosscheck.py) renders the predicted patch as positive and negative intent hypotheses, anchored to the authenticated fixture actor and exact utterance. No expected action or label enters inference. A patch needs entailment ≥.5 and the indicated gap against the opposing hypothesis on every action.

| Joint arm | Controls correct /12 | Harmful changes /12 | Both correct /12 |
|---|---:|---:|---:|
| No NLI |10|11|0|
| Gap 0 |4|1|3|
| Gap .2 |4|1|3|
| Gap .5 |3|1|2|

[Raw probabilities](neural_crosscheck.json). This post-hoc transfer on known probes is not independent validation. The English model's bilingual limitations and rejection burden make it unqualified. A structural [contract probe](neural_contract.py) separately blocks malformed fields, unauthorized members, mixed passive/action lists, duplicate targets and stale heads. It cannot determine whether a speaker merely quoted an action. It does not modify the measured arms.
