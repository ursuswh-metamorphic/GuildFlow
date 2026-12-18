# RI-2 experiment protocol proposal — Semantic Requirement Extraction + Dialogue State Tracking

## Research problem
RI-1: AD6 achieved 0.980 normalized literal F1 on validation, 0.237 discourse F1 and 3/12 exact discourse sets. Repeated inventory missed nine naturally occurring errors. Semantic F1 unmeasured. Scope macro-F1 0.514 is a separate downstream task. These diagnostics do not establish product safety.

## Literature and upstream artifacts
- ReqLens (Chakraborty et al., IJCNLP-AACL demo 2026): https://aclanthology.org/2026.aacl-demo.10/ ; https://github.com/pld4kor-dot/ReqLens . 13 projects, 5 runs, 99.2% unsupported rejection, 97.0% valid retention, 72.5% seeded-defect filtering, not free extraction semantic F1. Upstream artifact uses GPT-5.5-mini and embeddings; native inference was not replicated.
- Claimify (Metropolitansky & Larson, ACL 2025): https://aclanthology.org/2025.acl-long.348/ ; https://huggingface.co/datasets/microsoft/claimify-dataset . Selection/disambiguation/decomposition; sentence macro F1 91.2%, element macro F1 83.7%; prompt-based, public dataset with sentence-level claim labels, not atomic requirements. Official runnable repo not verified.
- OpenIE6 (Kolluru et al., EMNLP 2020): https://aclanthology.org/2020.emnlp-main.306/ ; https://github.com/dair-iitd/openie6 . Coordination analysis; CaRB(1-1) F1 46.4 vs 41.4 IMoJIE; regular CaRB F1 52.7 vs 53.5. Older dependencies. Actual neural inference pending.
- Dense X Retrieval (Chen et al., EMNLP 2024): https://aclanthology.org/2024.emnlp-main.845/ ; https://github.com/chentong0/factoid-wiki ; https://huggingface.co/chentong00/propositionizer-wiki-flan-t5-large . Propositionizer; 50 passages, non-faithful 1.3%, nonminimal 2.0%, non-standalone 3.1%; no completeness-gold guarantee.
- QA-SRL (FitzGerald et al., 2018) https://arxiv.org/abs/1805.05377 ; https://github.com/julianmichael/qasrl . 250k+ QA pairs, 64k+ sentences, semantic-role question answering.
- SOM-DST (Kim et al., ACL 2020): https://aclanthology.org/2020.acl-main.53/ ; https://github.com/clovaai/som-dst . Selective overwrite: carryover/delete/dontcare/update; 53.01 JGA on MW2.1.
- RefPyDST (King & Flanigan, Findings ACL 2023): https://aclanthology.org/2023.findings-acl.344/ ; https://github.com/jlab-nlp/RefPyDST . Python references, diverse retrieval; 49.6/62.3 JGA at 5% training data on MW2.1/2.4; original Codex model access needed for faithful replication. Pure update function executed here.
- FnCTOD (ACL 2024): https://aclanthology.org/2024.acl-long.471/ ; https://github.com/facebookresearch/FnCTOD . Function-schema selection, constrained state generation; GPT-4 average domain JGA 62.59 and overall JGA 38.71 in paper table 2.
- DistDST (Xu et al., EMNLP 2025): https://aclanthology.org/2025.emnlp-main.85/ ; https://github.com/lizequn/DistDST . Schema-only synthetic dialogue plus distillation; easy-to-hard 43.7 vs minimally complex 21.7 on MW2.1, ablation with 800 samples per group.
- Beyond Single-User Dialogue (Song et al., Findings EMNLP 2025): https://aclanthology.org/2025.findings-emnlp.1090/ . 1000 MultiWOZ2.1 dialogues with added second speaker; all six tested models decline; code/data download not verified. Second speaker generally preserves original goal; real disagreement not evaluated.
- LongMemEval (ICLR 2025): https://github.com/xiaowu0162/LongMemEval ; https://arxiv.org/abs/2410.10813 . 500 questions on memory, update, temporal and abstention.
- CheckDST: https://github.com/wise-east/CheckDST ; perturbation tests, paraphrases and coreference.
- GCA: https://aclanthology.org/2024.lrec-main.699/ ; evaluate state changes rather than repeatedly counting inherited mistakes.
- SGD (Rastogi et al., AAAI 2020): https://github.com/google-research-datasets/dstc8-schema-guided-dialogue ; CC BY-SA 4.0 dataset. 
- CaRB (Bhardwaj et al., EMNLP-IJCNLP 2019): https://aclanthology.org/D19-1651/ ; https://github.com/dair-iitd/CaRB ; copies at pinned OpenIE6 commit.

## Proposed architecture
1. Source spans + immutable provenance and speaker IDs.
2. Candidate extraction: explicit speech act, predicate, arguments, modality, polarity, applicability, coreference, shared predicate, condition and bundle relations.
3. Disambiguate only using authorized observable context; unresolved becomes NEEDS_CLARIFICATION, not inferred commitment.
4. Generate typed events against stable requirement IDs: ADD, UPDATE, WITHDRAW, REPLACE, CONFIRM, CONTEST, NOOP, CLARIFY. Confirm here records a speaker's expressed assent, not a valid signature.
5. Schema validation and deterministic reducer (append-only event log, read derived candidate state). Every proposed change has exact source span and version. No direct generation of canonical signed state.
6. Separate signed agreement from conversational candidate layer. Human reviewers and existing governance exclusively determine signature, vote, escrow and release. AI outputs are advisory.

## Experiment design
A0 existing RI-1 AD6 / current LLM, fixed inputs and exact repo commit.
A1 direct schema-constrained LLM current turn / full history; compare matched prompt and token budgets.
A2 OpenIE6 or QA-SRL-based predicate proposals + identical LLM schema; don't drop modality or negation.
A3 adaptation of Claimify selection/disambiguation/decomposition, single-call and staged arms across equal tokens; independent completeness check later.
A4 Propositionizer learned baseline with fixed postprocessing, English only unless evaluated.
B0 direct full-state regenerate; B1 latest-turn reset; B2 union; B3 SOM-DST/RefPyDST-style typed delta; B4 FnCTOD schema plus delta; B5 speaker-aware typed delta + explicit reference resolver.
Cross A best two x B best two and isolate the extraction vs tracking errors with gold event oracle. Do not execute generated Python or arbitrary code; parse only typed JSON and validate enumerations.

## Independent GuildFlow benchmark (PROPOSED, not collected)
240 dialogues, 6-20 turns, 2-5 speakers, approximately balanced Vietnamese/English, use publicly permitted or consented conversations plus separately flagged synthetic stress cases. Project/domain and template-family grouped split 120 dev, 40 validation, 80 held-out. Freeze test outside agent-visible optimizer context. Two independent reviewers, separate blind labels, adjudicator. Obtain consent before private data/model upload. Label source intervals, speaker, request/quote/intent, target IDs, action/object, polarity, modality, conditions, candidate event type and resulting state after every turn. Distinguish no action/unknown and ambiguous referents.
Families: coordinated verbs/objects, condition and exception, joint bundle/disjunction, implicit references, partial correction, scope removal, speaker conflict, quote vs instruction, acceptance vs assent, long-context, adversarial/authority, Vietnamese mixed-language and negation. Include hard matched counterfactual pairs and benign controls.

## Metrics and gates (proposed)
Atomic semantic precision/recall/F1 via blind one-to-one adjudication; unsupported additions, omissions, source-span recall, condition/polarity accuracy, complete set accuracy. DST per-turn state exact match/JGA, typed delta F1, update/delete/keep recall, speaker attribution, stale retention, unrelated loss and unknown/abstention tradeoff. Evaluate error propagation and latency/tokens; bootstrap by dialogue, report estimates and confidence intervals, subgroup support.
Selection thresholds proposed: atomic semantic F1 >= .85 and state JGA >= .80; critical condition recall >= .95, no observed unauthorized signed-state/financial action in deterministic safety tests. Sample-size limitations and confidence bounds must be reported; zero observed failures is not proof of no risk. Require improved paired performance over A0/B0, no unacceptable safety regression, separate quality-cost frontier. Don't use paper benchmarks as GuildFlow targets.
No production integration or paid run until explicit gate review. Record complete raw predictions, splits/hashes, environment/model, settings, retries, costs, errors. Preserve negative results and use newly withheld material for final acceptance.
