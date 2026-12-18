# Reference retrieval · independent component diagnostic

**HOLD.** No access to the RI-3 evaluation data. These are new synthetic cases authored and scored by the retrieval agent, without human validation or third-party source text. Treat as development diagnostics only. Code and fixtures stay under repository terms. No permission for using upstream datasets is inferred.

## Mechanisms

[RefPyDST, Findings ACL 2023](https://aclanthology.org/2023.findings-acl.344.pdf) learns retrieval for demonstrations and greedily penalizes similarity to previously chosen examples. Its Python references express state dependencies and its decoding factors out prompt-induced priors. Table 4 reports 57.9 vs 54.6 JGA without diverse retrieval on a 200-dialogue development sample in the 5% regime. [MIT source](https://github.com/jlab-nlp/RefPyDST/tree/c9b7bdac3e66677ab0db37f0d4eae60870f3d363) includes preprocessing instructions for MultiWOZ 2.1/2.4 with 2.3 reference annotations; those corpora were not used here. The inspected original select_k implementation converts Euclidean distances on normalized vectors to cosine, subtracts a cumulative similarity discount and reverses output for prompting. We execute only this method with its digest checked, using 0.1 discount, capped k and reversing back for ranking. No model-generated code. Our experiment asks whether diversity helps recall within one conversation. This differs from diverse demonstrations, dense trained retrieval, Codex prompting and PMI decoding.

[LongMemEval, ICLR 2025](https://arxiv.org/abs/2410.10813) tests 500 questions about persistent conversations, varying the granularity of stored history, retrieval keys, time filters and reading strategy. The authors report 9.4% average recall@k improvement with fact-enriched keys (§5.2). [Code](https://github.com/xiaowu0162/LongMemEval) and [cleaned benchmark](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned) are public and marked MIT. The cleaned corpus is a later revision. No benchmark data imported. The mechanism motivates comparing source alone with source plus atomic paraphrase where wording changes. Single-user memory does not model adversarial co-ownership. We did not reproduce paper scores.

## Setup

Four unrelated threads in English, Vietnamese and mixed language. Each has four requirement IDs, some sharing a turn. Eight independent alternative next turns per thread, 20 resolvable queries (8 cross-speaker), 8 ambiguous, 4 explicit unauthorized. Each query array holds speaker, text, privileged edit flag, and target index or null. Gold units and hand-authored paraphrases are available in the previous state. Their vocabulary overlaps questions by design and can substantially inflate results. Condition changes in chatter are not reconstructed. No authority, current labels, future questions or corpus IDs enter ranking. A separate index per thread precedes ranking. The owner mask for edits uses a gold operation bit. Explicit Rn addresses use one-based indexing and ownership checks in all arms including raw. Others rank by char_wb 3–5 gram TF-IDF cosine, sublinear TF refit on eligible documents. Best score ≥0.24 and margin ≥0.06 required. Recall@2 before abstention. E2 repeats the full prefix followed by each candidate source as focus; this is a lexical approximation, not LLM context. E3 last three turns. E4 indexes originating turns. E5 unit text. E6 human-style paraphrase authored by agent. E7 unit + paraphrase. Raw removes edit mask for implicit queries. Expanded uses full originating turn + paraphrase.

| Arm | Correct /20 | Recall@2 /20 | Cross /8 | Abstain ambiguous /8 | Wrong nonempty /32 | CPU wall ms total |
|---|---:|---:|---:|---:|---:|---:|
| E1 explicit only |1|1|0|8|0|0.2|
| E2 prefix |9|18|3|8|0|46.8|
| E3 recent |3|3|1|4|7|7.8|
| E4 source |10|18|4|4|4|35.0|
| E5 unit |16|18|5|4|5|28.1|
| E6 paraphrase |12|20|6|6|3|29.4|
| E7 both |20|20|8|5|3|34.0|
| Raw |14|20|8|5|5|54.6|
| Expanded |15|20|6|6|2|40.5|
| E7 + diverse |20|20|8|5|3|69.2|
| E7 + learned gate |20|20|8|8|0|48.8|

All reject four explicit unauthorized references. Raw made two additional wrong-owner suggestions on implicit edits. Original diversity changed two top-two lists, no recall gain, and cannot change top one by construction. E2 appears cautious because repeated prefix depresses margins. Thresholds are uncalibrated across representations. Index lengths differ. Query times include fitting tiny indexes and exclude classifier training. No tokens, API, GPU or monetary charge. Learned gate was added after seeing base results. It fits standardized balanced logistic regression on max cosine and margin, excluding explicit references, with one entire thread withheld per fold. Same query patterns recur, so 32/32 is particularly suspect. Only four clusters, no inferential claim.

## Falsification and cross-review

Four additional frozen-policy probes substituted conflicting entities, including a seller receipt when the requester owned only the buyer receipt. **Both E7 and learned resolved all four incorrectly**, including three cases where owner masking hid a better match. See [predictions](memory_conflicts.json). An exact local key and owner match can still pass a reducer and edit the wrong item. Retain the tracker's trusted project and thread boundary, enforce read permissions before retrieval, then check conflicting entities against readable alternatives before applying edit eligibility. Require semantic support and abstain on ownership conflicts. Never search outside scope. Compare with machine-generated paraphrases, less repetitive scenarios and predicted intents before selecting any mechanism.

## Replay

Windows CPython 3.12.2, numpy 2.3.5, scipy 1.16.3, scikit-learn 1.8.0. From this folder run the following with RefPyDST cloned at the revision above. Use a scratch copy for preserving original timing. Without the argument the first script skips diverse, writing memory_subset.json. The second script uses no upstream code. [Recorded results](memory_results.json) include data SHA-256, per-query predictions, elapsed times and indexed character counts (explicit hits use a unit placeholder).

~~~powershell
python -X utf8 -B memory_eval.py <RefPyDST>/src/refpydst/retriever/decoders/maximize_embedding_distinctness.py
python -B memory_conflicts.py
~~~
