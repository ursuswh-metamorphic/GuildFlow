# Prospective questions and evidence status

The initial endpoints are in [protocol](BENCHMARK_PROTOCOL.md). No unregistered model inference. The following follow-up is specified before measuring candidate discrimination.

## R5 · can simple retrieval act as the evidence gate?

The ContractNLI development retrieval check showed greater recall on raising k, but weak complete evidence recovery. Alternative hypotheses are lexical mismatch, distributed evidence, and a missing semantic verifier. Use the published ReqLens Track 1 pool, all 13 projects, 650 rows. Expose only candidate text and source documents to scoring. Origin, ID and seed fields disclose labels and are prohibited features. Use the reviewed evaluation chunker. Score query token coverage in the top one, three and eight chunks ranked by coverage. Compare at a fixed 0.8 inclusion threshold and also require complete token coverage as a stricter ablation. These are diagnostics, not optimized or recommended operating thresholds.

Report per-project and macro rejection of fakes and retention of gold. Separately probe direct inclusion of an unchanged sentence under negation. Reject lexical coverage as a standalone semantic gate if it allows the negated control or fails to separate supported and fake items. A higher score with eight chunks receives more information. Do not confuse an ID-based oracle with text verification. No iterative tuning on this pool.

## Other hypotheses

* Scope loss could arise from merged atoms, missing constraints, context length, or model choice. Same text and verifier with segmentation toggled isolates a narrow structural effect. Live causes unresolved.
* Graph false positives could be caused by wrong seeds, adjacency or time. Compare each separately and introduce independent information only in a labelled oracle.
* Timing and option safety are different. Hold urgency and choices fixed before changing selection policies. Selection cannot measure whether the missing option would have been generated.
* Evidence overclaim could result from stale references or missing coverage. Hold the citation valid and vary what it supports, then tamper with an issuer record independently.
* Narrative filtering could suppress benign quotes and miss other languages. Measure both. Downstream authority must remain fixed independently of text.

## L1 · live mixed-scope diagnostic

The pre-existing collective scope schema may collapse distinct decisions even when generation splits both actions. Alternatively the first failure may be extraction, citation, grounding or provider availability. Inspect the first point of loss and distinguish missing decisions from contradiction. Separating the tasks changes both instructions and information flow. This pilot cannot isolate their individual causal effects.
