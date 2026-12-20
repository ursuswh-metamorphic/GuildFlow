# RI-5 · Research checkpoint · HOLD

[D5.3 semantic verification](VERIFICATION_RESULTS.md) · HOLD. Helium returned 30/40 contexts before HTTP 429. Correct paired decisions on 10/14 old pairs covered live. Local checks rejected 12 inconsistent bases. All 14 injected shared errors bypassed agreement checks offline. Resume only missing contexts after quota recovery.

[D5.2 single-turn Helium and memory repair](CAUSAL_RESULTS.md). 24/24 base turns and 12/12 paired repairs matched. Simple lookup repaired the same stale values. All 14 offline corruptions changed advisory state. HOLD. Next isolate paired contexts and test missing or superseded records.

[Multilingual Helium D5.1 and supplemental endpoint](DIALOGUE_RESULTS.md). 96 synthetic dev turns, 12/12 block endpoints and 17/17 edits correct. Five attempts including one transient. Injected corruptions exposed 18 unsafe reducer acceptances. HOLD. Next evaluate fresh causal histories and negation.

### Earlier results

**[4096 follow-up](HELIUM_4096.md)**. Default 9/10, MINIMAL 10/10, two default halves 10/10. Four new calls, 4255 tokens. 34 tests passed. Preserve both journals. HOLD.

### Prior pilot

**[Live Helium results](HELIUM_RESULTS.md)** - 7/7 named, 7/7 numeric on the same cases. The final batch was truncated, scoring 0/10. 28 tests passed. No additional calls.

Based on 739716d. Eight separate research roles contributed in detached worktrees. No application, UI, financial, credential or prior research files are part of this change. No new T4 allocation or training. Owner credential remains local.

* [Audit](02_PREVIOUS_RESEARCH_AUDIT.md) and [capability](04_MODEL_CAPABILITY_BENCHMARK.md). 266 unique development prompts. None reached the 240-token Qwen output limit. Only two of 85 corrections began with the right operation. 68/68 named responses were nested. Quantization, model and thinking effects remain unidentified.
* [Provider](03_GEMINI_PROVIDER_SETUP.md) and [frozen microprobe](live_protocol.md). Discovery worked. Four live Helium generations completed the dispatch budget. See [results](HELIUM_RESULTS.md). The owner screenshot shows Hydrogen peak limits 5 RPM, approximately 250k input TPM and 20 RPD. It does not show the project tier, remaining requests or Helium text limits. Shared Chrome tab startup failed again after reset. No billing change.
* [Dataset](05_DATASET_SPECIFICATION.md), [human review](06_ANNOTATION_GUIDELINES.md), [scoring](07_EVALUATION_PROTOCOL.md). 1152 turns across nine synthetic projects. Test labels stay outside Git. The independent critic recomputed 50 M2 reports. The 384 validation turns shrink to 45 distinct messages after number masking.
* [Component results](16_COMPONENT_LEADERBOARD.md), [failures](20_ERROR_ANALYSIS.md), [decision](25_PRODUCTION_READINESS.md). No deployable method. Serious semantic and authority counterexamples remain.
* [Replay](26_REPRODUCIBILITY_GUIDE.md) and [continuation](27_CONTINUATION_CHECKPOINT.md). Eleven CPU script replays passed. Three edit tests, five cue controls and eight provider controls passed. No independent human labels, matched live comparison, broad paper benchmark replication or locked end-to-end evaluation yet.

## Continuation · Gemini remains the live candidate

The [archived comparator](qwen/paired.md) separates format from event errors using existing dev outputs only. No new Qwen execution. The owner confirmed Free Tier and authorized Helium. Remaining quota is unknown. Provider journal now blocks new prompts after an unresolved provider failure. Offline checks passed with python -B -X utf8 qwen/paired.py, python -B -m unittest test_pairs test_cues (8), python -B -m unittest discover -s editing (3), SDK environment python -B -m unittest provider_checks test_provider (10), Ruff check and format check.
