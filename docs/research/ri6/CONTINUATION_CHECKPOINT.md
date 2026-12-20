# RI-6 neural research checkpoint · HOLD

The owner correction supersedes earlier candidate recommendations. E1–E3, Clause, Alias and Guarded Alias remain diagnostic controls. Only neural methods infer meaning. A deterministic validator checks structure, membership, evidence, revision integrity and state transitions in isolation. No inference creates authority. No changes to the application, UI, contracts, billing or chain.

## Evidence and decision

- [Research matrix](NEURAL_RESEARCH_UTILIZATION_MATRIX.md) and [upstream component execution](UPSTREAM_COMPONENT_REPRODUCTION.md) separate original code paths, oracle controls, adaptations and unavailable experiments. [Protocol](NEURAL_PROTOCOL.md) and [challenge provenance](nb_notes.md).
- [Extraction](NEURAL_EXTRACTION_EXPERIMENTS.md), [state tracking](NEURAL_DST_EXPERIMENTS.md), [entailment](SEMANTIC_ENTAILMENT_EXPERIMENTS.md) and [temporal memory](TEMPORAL_SEMANTIC_MEMORY.md). Raw outputs are linked by experiment.
- [Candidate coverage](HYBRID_NEURAL_SYMBOLIC_ARCHITECTURES.md), [matched results](MATCHED_BENCHMARK_RESULTS.md), [ablations](NEURAL_ABLATION_STUDY.md), [costs](COST_QUALITY_PARETO_FRONTIER.md) and [adversarial review](INDEPENDENT_ADVERSARIAL_REVIEW.md). These are component comparisons. Three historical long streams, one new 48-turn diagnostic and 12 contrast pairs do not constitute independent human evaluation. Turns are correlated. No significance claim.
- [Selection decision](ARCHITECTURE_SELECTION_DECISION.md). Training diversity raised action F1 on the fresh diagnostic from .128 to .551 while increasing long passive-turn mutations from 9 to 19. Even perfect ranking could find at most 12/94 targets in predicted memory. Preserve original evidence and test history recovery before tuning a retrieval cutoff.

## Recheck without a model download

From docs/research/ri6 on Windows. CPU Python 3.12.2, torch 2.5.1+cpu, transformers 4.45.2 and numpy 1.26.4 for the local modeling environment. Run the evidence checks without regenerating variable timing fields.

```powershell
python -B -X utf8 -m unittest test_neural nm_tests nv_tests
& ../../../.venv-ri5/Scripts/python.exe -B -m unittest test_long test_extraction test_evidence test_tracker mem_tests sv_tests integration_tests
& ../../../backend/.venv/Scripts/ruff.exe check . --output-format concise
& ../../../backend/.venv/Scripts/ruff.exe format --check . --output-format concise
```

Observed 9 passes including replay from saved logits, table regeneration and structural rejection. Legacy suite 32 passes and one expected failure on conditional cancellation. Ruff checks passed and 114 files formatted. Initial overlap check detected a repeated sentence. The exploratory refit dropped the training copy only. Preserve the original run. Fresh fixture digest verification now normalizes CRLF before comparison.

## Model regeneration

Only in a disposable checkout with reviewed local weights and archives. Follow the upstream component report for pinned sources, [NLI setup](nv_protocol.md), [memory setup](nm_protocol.md) and [Qwen cache](../ri2/local_model.py). Local paths and external weight files are prerequisites. The following scripts cover separate CPU experiments and archive replay. No hosted generation is needed.

```powershell
python -B -X utf8 nx_replay.py
python -B -X utf8 neural_run.py
python -B -X utf8 nd_oracle.py
python -B -X utf8 nm_probe.py
python -B -X utf8 neural_rank.py
python -B -X utf8 nc_probe.py
python -B -X utf8 neural_refine.py
python -B -X utf8 nv_probe.py
python -B -X utf8 nv_overlap.py
python -B -X utf8 nh_compare.py
python -B -X utf8 neural_crosscheck.py
python -B -X utf8 neural_order.py
python -B -X utf8 neural_proposition.py
python -B -X utf8 neural_tables.py
```

## Resume conditions

1. The previous D5.3 sample remains 30/40. Four logged 429s for the missing input and no verified recovery. Zero new cloud generations here. Exact live quota unknown. Check the correct Free project before a new authorized run. Preserve spent journals and stop on rejection.
2. Freeze unseen multilingual dialogue families, prefix-only inputs and blinded independent annotations with adjudication of witnesses, scope, conditions and referents. Keep all exposed examples out of selection. Measure atomic and semantic F1 separately from count, operation and tuple metrics.
3. Run matched N0–N7 including genuine N2 Gemini decomposition, historical reconstruction from raw evidence, full N6 integration and adaptive N7 routing. Compare equal calls, latency and tokens, injected state damage and recovery, per-dialogue uncertainty and unrelated fields. Repeat independent criticism on complete systems before applying the [unchanged gates](23_PRODUCTION_READINESS.md). No promotion before review.
