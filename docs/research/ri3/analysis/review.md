# Independent scoring review · HOLD

I read the RI-3 dataset specification, tracker, retrieval and security reviews. I used only development and validation data. I did not see test examples, test labels, model outputs or the final model implementation. This is an independent agent assessment of experimental design, not human adjudication.

## Why a second score matters

[Aksu and Chen, Granular Change Accuracy, LREC-COLING 2024](https://aclanthology.org/2024.lrec-main.699/), §§4–5, identify repeated historical penalties in JGA. They count missed, wrong, correct and excess changes and distinguish slot detection from exact values. Their full-shot study ranks SOM-DST first by GCA and T5 first by RSA. [Code](https://github.com/cuthalionn/Granular_Change_Accuracy), [MultiWOZ](https://github.com/budzianowski/multiwoz) and [SGD](https://github.com/google-research-datasets/dstc8-schema-guided-dialogue) repository pages were accessible. No upstream corpus or code imported. Fixed slot changes cannot capture every advisory speech act. I implemented controlled perturbations instead of claiming to reproduce GCA.

## Counterfactual scoring experiment

From analysis run `python -B review.py` in the assembled checkout. The isolated worktree initially lacked corpus files. Actual successful rerun used `python -B review.py G:/GuildFlow/docs/research/ri3` with Python 3.12 and the frozen dev/val files. Ruff check passed. [Per-dialogue observations](review.json) include input digests and mismatched turn indices. No model, network inference, token or API cost. All variants start from gold events and use the same reducer for predicted and reference states. This experiment tests the scorer's sensitivity, not independent reducer correctness.

| Intervention | Dev raw event matches /33 | Dev exact states /33 | Val raw event matches /37 | Val exact states /37 | Val changed states correct /25 |
|---|---:|---:|---:|---:|---:|
| Gold | 33 | 33 | 37 | 37 | 25 |
| Omit first non-idle event per dialogue | 27 | 2 | 31 | 6 | 2 |
| Omit last non-idle event per dialogue | 27 | 24 | 31 | 30 | 19 |
| Change all CLARIFY to NOOP | 30 | 33 | 34 | 37 | 25 |
| Reverse two-item ADD order | 32 | 29 | 36 | 33 | 22 |

The same six injected omissions produced 13 subsequent validation rejections when early and zero when late. A valid current decision can be unrecoverable after an earlier missing ID. The first and last edits differ by operation type, so these results do not isolate position causally. Raw event accuracy ignores runtime rejections. Report both proposed and accepted events, abstentions on unclear references, JGA, changed-state JGA and error duration. Include invalid output attempts in denominators. Omitting clarification passes a pure JGA gate. Reversing item order preserves all 37 unordered event matches but binds later unchanged reference keys to different content. Use source order for identifiers or compare via a stable one-to-one map and propagate it to future references. Do not reorder independently on each turn.

## Review of competing proposals

- Prefix versus current-turn inference changes both available information and actual token use. Report context tokens, decoder budget and wall time separately. Give the current-turn arm a fair extraction-only comparison, since it lacks historical IDs. Compare identical prefixes and models for staged versus direct inference. Count every selection call, including rejections. A dropped request at selection cannot be recovered by a better decomposition stage.
- The retrieval study uses an oracle edit bit, curated aliases and gold prior memory. Wrong-owner counterexamples defeat a mask that discards disconfirming evidence too early. Compare contrastive retrieval within authorized read scope followed by edit eligibility, with ambiguity abstention. Do not promote component scores to free-running target accuracy.
- The lexical validator can suppress invented terms but ignores semantic polarity or quotation intent. Pair validator on/off on the *same* cached raw candidates for immediate effect and separately rerun when state feeds later prompts. These estimate different effects. A validator rejecting every change can appear safe. Include benign rejection and unsupported change counts jointly.
- Six validation scenarios make best-of-many selection unstable. Freeze a single challenger and comparator before test. Seven pairs provide at most 128 paired sign assignments. Report paired bootstrap with full pair members, leave-one-pair-out influence and counts. With a single pair per perturbation, no language- or phenomenon-level generalization claim is defensible. Human semantic acceptance remains unresolved.
