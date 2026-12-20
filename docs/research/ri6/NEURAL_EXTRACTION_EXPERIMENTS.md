# Neural extraction · archived counterfactual replay

**Result.** Keep the original attributed source and allow several atomic duties to cite one source span. Reject the assumption that each proposition is a distinct obligation. A separately generated paraphrase can be useful retrieval metadata but is not a new independent witness.

## What was executed

Run `python -X utf8 -B nx_replay.py` in ri6 (standalone process to isolate RI-3 module names). [Output](nx_results.json) includes item proposals, witness indices, holds, counts, source hashes and historical costs. It uses [RI-3 scoring](../ri3/experiments/evaluate.py) and its [reducer](../ri3/implementations/tracker.py), verifies every dev prediction against its original registry and reproduces the metrics of six arms. An early implementation reused mutated arrays between ablations. Final replay deep-copies each series before each intervention and checks policy isolation. No validation or test predictions opened. No new generation, API costs, GPU or human labels.

Qwen3-8B NF4 revision b968826d9c46dd6066d109eabc6255188de91218, greedy T4 archive, [joint prompt](../ri3/prompts/compact.txt), [compact implementation](../ri3/implementations/compact.py), [archived outputs](../ri3/predictions/dev-gate.json). On 33 development turns from six English, Vietnamese and mixed projects, exact items include operation, target, action, object, condition, modality, polarity and logical relationship. State binds speaker from original turn metadata. The item metric alone cannot certify speaker accuracy. Counts below exclude invalid events rejected by the frozen reducer.

| Arm | True hits / predictions / 14 labels | Conditional hits /8 | Exact events /33 | Joint states /33 | Sequences | Input + output tokens |
|---|---:|---:|---:|---:|---:|---:|
| direct |1/1/14|1|1|2|33|15368|
| select |1/1/14|1|1|2|66|30291|
| compact |4/6/14|3|11|8|33|18871|
| flat |4/9/14|3|11|8|33|18951|
| flatdemo |6/10/14|5|13|8|33|19310|
| gate |6/7/14|5|12|11|59|34030|

Select's unconstrained extra inference buys no item gain. Gate constrains an operation digit before regenerating arguments only on active operations. Against joint compact extraction it improves strict item F1 from .400 to .571. Retrieved examples in flatdemo give the same number of true items as gate at 43% fewer tokens, but three extra incorrect items. Sequence counts are generated inputs, not HTTP requests. Shared prefixes, differing prompts, predicted histories and demonstration counts confound architectural attribution.

## Proposition-first constraints vs extraction-first evidence

The original [Dense X checkpoint run](../ri3/analysis/atom.py) generated [11 propositions](../ri3/analysis/atom.json) from exactly the same ten English turns, using [published weights](https://huggingface.co/chentong00/propositionizer-wiki-flan-t5-large/tree/aaa3ddeef7ac710cdbfa3ae306fa2c6fec21884a) on CPU. Rechecked input hash, per-turn text, speaker, and recorded weights digest. We did not reload weights. Ten historical sequences added 196 input and 149 output tokens and 15.482 s CPU without model loading. Qwen and FLAN tokenizers differ.

* Proposition-first **oracle capacity** asks whether each annotated action/object/condition fits an emitted string by literal containment. Three distinct slots can cover four gold duties only if the badge proposition is reused. Capacity rises from 3/4 to 4/4 when sharing is allowed. No stance or logical relation can be inferred from that count.
* Extraction-first **actual replay** takes the archived Qwen proposals without consulting gold. For each item it checks casefolded literal action/object/condition support in the current string or FLAN units, then replays the original reducer. Unit enforces distinct witnesses per item. Reuse permits one-to-many alignment. Every arm retains RI-3 source validation. No additional keyword interpreter. This tests witness ordering constraints, not a fresh model conditioned on paraphrases.

| Gate on 10 English turns | True hits / predicted /4 | Conditional hits /3 | Exact events /10 | Joint states /10 |
|---|---:|---:|---:|---:|
| Original or literal |3/3/4|3|6|3|
| Unit |1/1/4|1|3|1|
| Reuse |3/3/4|3|6|3|

The badge conjunction shares a deadline. Demanding separate units removes both duties and breaks subsequent references. Flatdemo similarly drops from 3/4 hits to 1/4. Reuse cannot repair a fabricated answer to the older-device question, documented in the [agent audit](../ri3/analysis/atom.md). A high embedding score can preserve topic while inverting communicative force. Before attaching retrieval scores to accepted changes, test swapped polarity, actors and alternatives under the same retrieved evidence. Use Claimify's contextual disambiguation before splitting, OpenIE6's coordination structure with explicit connector retention, and ReqLens-style evidence references on every proposed field. These are adaptation recommendations. No full Claimify, OpenIE6 or ReqLens pipeline or paired neural order reversal ran here. See [source audit](../ri2/semantic/README.md).

## Local causal LM interventions

[Qwen2.5-0.5B-Instruct](../ri2/local_model.py) CPU revision 7ae557604adf67be50417f59c2c2f167def9a775, weight SHA256 fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe. These are constrained next-digit logits. No text completion or hosted call.

The [order experiment](neural_order.py) froze [18 utterances](order_inputs.txt) and [labels](order_labels.json) at 09d23a8. Six per language group. Predict no action, add or change and a count from zero to two. The second pass sees the first prediction. [Scores and logits](order_scores.json) give joint prediction 5 paired hits, 8 correct intents and 7 correct counts. Count first gives 2, 2 and 8. Intent first gives 3, 6 and 6. No zero versus nonzero contradictions. Single-turn cardinality cannot establish correct attribution or decomposition.

[Proposition contrast](neural_proposition.py) reads ten English originals paired with [archived Dense X outputs](../ri3/analysis/atom.json). Read the original once, sum per-unit predictions, or show the original and units together. Correct counts were 7, 7 and 8 of ten. Sum of clipped count overlaps was 0, 0 and 2 of four. The seven empty cases inflate accuracy. No evidence of semantic equivalence follows from a count match. [Outputs](neural_propositions.json) cover 10, 11 and 10 sequences and 634, 706 and 773 input tokens. See [costs](COST_QUALITY_PARETO_FRONTIER.md). Reusing cached units excludes upstream inference time.
