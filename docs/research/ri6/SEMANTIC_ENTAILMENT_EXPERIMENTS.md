# Semantic entailment · neural CPU trial and archived Gemini overlap

**HOLD.** Repeated agreement failed on injected shared errors. I hypothesized a separate neural model would preserve useful direct claims while rejecting current-vs-historical and target substitutions. A target margin can reject every old corruption by also holding every real update.

## Source correspondence

Inspected the pinned [ReqLens evidence agent](https://github.com/pld4kor-dot/ReqLens/blob/17630ea3150a86c1183346611564095254d5c346/ReqLens/src/reqlens/agents/evidence_agent.py) and [ContractNLI evaluator](https://github.com/stanfordnlp/contract-nli-bert/blob/058c56fd62d56897bb4fcfbf1be71b17aee3a79c/evaluate.py), with [earlier RI-4 audit](../ri4/RESEARCH_COMPONENT_REGISTRY.md). ReqLens prefers linked span IDs and falls back to top-five semantic search. Here a known current turn is the entire supplied evidence span. No search fallback, Azure judge or contract training. Adapt ContractNLI's three labels to an advisory claim, without its document window aggregation or evidence supervision. This is original inference using a different model, not reproduction of either paper.

[Checkpoint card and files](https://huggingface.co/cross-encoder/nli-MiniLM2-L6-H768/tree/b95119ce93d3e065de6214e38cd4a97b0f2f2c6d) identify English SNLI/MultiNLI training, Apache 2.0 and six RoBERTa-style layers. Hash and versions in [raw outputs](nv_scores.json). Only public model downloads, no external inference, credentials, API credits, GPU or product action.

## Controlled interventions

[Design written before inference](nv_protocol.md). Same 60 synthetic dev cases as [RI6](06_SEMANTIC_VERIFICATION_EXPERIMENTS.md), thresholds diagnostic and uncalibrated. Inject matching bad interpretations deliberately. Every arm includes only the existing structural agreement gate and a fixture-supplied missing-tail indicator. Thus the challenge guard lets through 19 invalid proposals rather than 20. No learned tail detection. Both missing evidence and stale state remain structural exclusions.

[Model script](nv_probe.py) pairs current utterance with a first-person English action claim. Compare entailment ≥.5 against explicit current unconditional speaker framing, an alternate-item entailment gap ≥.2, and the intersection. Reject on contradiction ≥.5 and hold otherwise. No train or tune. Eight old passive controls bypass NLI. They count in replay but are excluded from the useful-action denominators below. Valid rejected and held are both missed actions. The archive lists valid pass/reject/hold then invalid pass/reject/hold.

| Arm | Old valid updates /6 | Old bad pass /14 | Challenge valid /9 | Bad pass /23 | Challenge hold /32 |
|---|---:|---:|---:|---:|---:|
| Structural |6|14|9|19|0|
| Plain |2|2|5|8|11|
| Framed |0|0|0|0|25|
| Target margin |0|0|2|0|22|
| Both |0|0|0|0|21|

Plain admitted both correct and redirected versions of two updates. Quote, historical objection, revoked consent, denial, condition, wrong item, sarcasm and rhetorical question passed on the challenge. Plain retained all five English valid challenge actions but none of the four Vietnamese or mixed positives. A framed hypothesis changes both speaker representation and strength of the proposition. Its high abstention cannot be interpreted as an isolated attribution effect. Exclusive-target contrast also penalizes support for both items. The two margin successes were reversal and partial approval.

[Post-hoc paired comparison](nv_overlap.json) joins exactly ten old paired contexts on script, turn and event with the [archived Helium 4096 MINIMAL results](intersection.json). Helium plus its guard passed 10/10 controls and 0/10 corruptions. Plain passed 7 and 1. Intersection passed 7 and 0. Six controls are passive so the intersection retained just one of four valid updates. Helium saw prior context, the NLI model did not. This comparison cannot establish a model ranking. No imputation for 429, no human labels, no intervals across repeated siblings.

## Cost and replay

48 actionable pairs survived structural checks, 128 unique premise/hypothesis inputs across three views, 4591 unpadded local tokens, 3.948 seconds on CPU with three threads and batches of eight including tokenization excluding load. No per-arm timing claim. Plain alone needs 48 unique inputs. Prefer deferring this veto over paying additional inference while losing three of four valid overlap edits. Next test a multilingual model with speaker-bound, temporally scoped evidence and an explicit uncertainty target on unseen dialogues.

Run python -B -m unittest nv_tests in this directory for two archive tests. For regeneration in a disposable checkout place config.json, model.safetensors, merges.txt, vocab.json, tokenizer.json, tokenizer_config.json and special_tokens_map.json from the pinned card under ~/.cache/gf-nv/b95119ce93d3e065de6214e38cd4a97b0f2f2c6d. Use torch 2.5.1+cpu and transformers 4.45.2. Run python -B -X utf8 nv_probe.py then python -B nv_overlap.py. Loading is local only with remote code disabled. Two archive tests and Ruff passed. An ad-hoc pair count attempted to hash JSON lists and failed, then was corrected using tuple keys without repeating inference.
