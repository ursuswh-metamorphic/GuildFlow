# 07 · RI-3 provisional negotiation corpus v1

Original synthetic conversations authored directly by a dedicated dataset agent. No external conversation corpus, personal records, API, paid model, or RI-2 prompts were used as source material. Names are fictional. Labels are the same author's provisional interpretations. No human annotation, adjudication or independent semantic validation. No separate public dataset license granted. Obtain owner authorization before redistribution or reuse outside this research.

| Split | Dialogues | Independent scenarios | Turns | EN / VI / mixed dialogues |
|---|---:|---:|---:|---:|
| dev | 6 | 6 | 33 | 2 / 2 / 2 |
| val | 6 | 6 | 37 | 2 / 2 / 2 |
| test | 14 | 7 | 94 | 6 / 4 / 4 |

Each scenario is its own project. Each split includes one extended scenario of 10, 11 or 14 turns respectively. Handwritten projects, casts and surface forms differ across splits. Pair members reuse everything except one turn. Each of speaker, polarity, condition, reference, intent, modality and connective varies in one pair. Lack of replication within perturbation type prohibits factor attribution. Test has only seven clusters. Bootstrap or permute by pair, never by individual turn. Dialogue lengths, roles and shorter motifs can still leak signals. Whole turn text, speaker names and full op sequences are disjoint across splits. Early draft failed the latter check. The dataset author changed one test pair before freezing to remove the overlap, with no model predictions consulted. Do not infer that arbitrary structural shortcuts are absent.

Inspired by [Song et al., Findings EMNLP 2025](https://aclanthology.org/2025.findings-emnlp.1090/), which adds a second user using speech acts, this diagnostic varies the speaker at fixed wording and separates stances from mutations. The paper's reported decline motivates checking speaker confusion, with no score transfer. No upstream corpus imported or implementation reproduced. Repository and dataset availability unconfirmed. A typed reducer can reject a wrong owner but cannot infer true intent, choose between two valid targets, or decide whether a quote is a request. Evaluate speaker-only perturbations and unchanged unrelated entries separately.

## Freeze and controls

From datasets run python -B bias.py without optimization. It verifies all six SHA-256 values, stripping, operation groups, ID uniqueness, live references, ownership, inherited/contiguous content and single-turn pair differences. export.py derives inputs/*.jsonl from full JSONL. Route only speaker and text up to the current turn. Never pass the full file, identifier, pair, language, audit data or later turns to the predictor. Keep the scorer and labeling key outside inference. Repository access is not a sealed evaluation.

A development position-only majority predictor with lexicographically greatest tie break and unseen index default NOOP scores 10/37 validation and 32/94 test operations. Always NOOP scores 9/37 and 26/94. Final question mark as a binary clarification detector scores 33/37 and 82/94 against 34/37 and 84/94 always negative. This control does not test semantics. Length remains exploitable.

## Blind annotation kit

Give each of two independent bilingual annotators only the inputs, these rubric paragraphs and a separate blank form. Randomize order, isolate counterfactual siblings, hide predictions, other labels and original IDs. Present one prefix at a time. Return one record per turn with local dialogue code, zero-based turn, speaker, op, target, items, source intervals per field, optional alternate interpretations, ambiguity rationale and confidence. Record Unicode offsets [start,end) against original text and inherited source turn IDs. No future revisions to earlier answers. A third bilingual adjudicator first records a blind decision then resolves disagreements with reasons. Preserve both raw sets and report agreement before resolution. Use fresh projects for acceptance.

Blank record:

~~~json
{"dialogue":"","turn":0,"speaker":"","op":"","target":"","items":[],"field_spans":[],"alternatives":[],"reason":"","confidence":null}
~~~

NOOP covers chat, quotations, hypothetical examples, non-prescriptive preferences and unauthorized instructions. CLARIFY asks to disambiguate. ADD creates stable turn:item keys. UPDATE retains the obligation with revised qualifiers. REPLACE substitutes an obligation. WITHDRAW removes it. Only the originating speaker edits or retracts. CONFIRM and CONTEST record individual stance only. Never infer signatures, votes or payments. A single op per turn is a simplification.

For ADD, UPDATE or REPLACE supply complete lowercase source action, object, condition including its trigger or empty string, modality MUST/SHOULD/MAY, polarity POS/NEG, logic SINGLE/AND/OR/BUNDLE. UPDATE may inherit unchanged terms. Two independently applicable duties take two AND items. Keep alternatives or indivisible packages together. Use empty target for ADD, NOOP and CLARIFY, original stable key otherwise. Include alternate readings of indirect requests, timing versus object modifiers and speaker ellipsis. Human semantic scoring should align meaning one-to-one, preserve conditions and groups and flag unsupported additions separately. Current synthetic files contain no independently verified spans.
