# RI-3 · Hybrid semantic requirement intelligence

**HOLD for production.** A single Qwen3-8B NF4 call with fixed examples, compact edits, local validation and selective state updates is the reference for another research round. It reconstructed 33 of 94 test states and preserved 3 of 10 conditions. It failed all eight exact corrections. These are synthetic, author-labeled diagnostics. No independent semantic acceptance result exists.

## Read the evidence

[Development](results/dev.md) · [Validation](results/val.md) · [Locked test](results/test.md) · [Pair resampling](results/paired.json) · [Changed-turn audit](results/pair_audit.json) · [Execution registry](results/registry.json)

The protocol and dataset were frozen at [d1dde03](https://github.com/ursuswh-metamorphic/GuildFlow/commit/d1dde0339f7db50272ad408fa1e63585d5c4998c). The first three GPU files are in [61642ca](https://github.com/ursuswh-metamorphic/GuildFlow/commit/61642ca4e451b36c4ed656bd0316df751ef83d20). The [selection lock](configs/lock.json) was committed at [df6d09e](https://github.com/ursuswh-metamorphic/GuildFlow/commit/df6d09e5fe2c706cc715be4040dca4503c77b517) before test transfer. The commit adding this index contains the test archive. For exact revision identification run `git log -1 --diff-filter=A -- results/paired.json` from this folder.

## Reports

- [01 · RI-3 research charter](01_RESEARCH_OBJECTIVES.md)
- [02 · Mechanism review](02_DEEP_PAPER_ANALYSIS.md)
- [03 · Replication boundaries](03_METHOD_REPRODUCTION.md)
- [04 · What each mechanism buys](04_RESEARCH_COMPONENT_MAPPING.md)
- [05 · Ordered hypotheses](05_HYPOTHESES.md)
- [06 · Historical and matched baselines](06_BASELINE_EVALUATION.md)
- [07 · RI-3 provisional negotiation corpus v1](07_DATASET_SPECIFICATION.md)
- [08 · Protocol v1 before GPU outcomes](08_EVALUATION_PROTOCOL.md)
- [09 · Compute and decoding](09_MODEL_SELECTION.md)
- [10 · Authoritative matrix and execution status](10_EXPERIMENT_MATRIX.md)
- [11 · Component results](11_COMPONENT_RESULTS.md)
- [12 · Controlled combinations](12_HYBRID_EXPERIMENTS.md)
- [13 · Failure analysis](13_ERROR_ANALYSIS.md)
- [14 · Debate and independent controls](14_RESEARCH_DEBATE_LOG.md)
- [15 · Single changes and limitations](15_ABLATION_STUDY.md)
- [16 · Frozen test, synthetic generalization](16_GENERALIZATION_RESULTS.md)
- [17 · Adversarial acceptance](17_SECURITY_EVALUATION.md)
- [18 · Compute versus accuracy](18_COST_PERFORMANCE_ANALYSIS.md)
- [19 · Retain compact as a research reference](19_FINAL_METHOD.md)
- [20 · HOLD](20_PRODUCTION_READINESS_DECISION.md)
- [21 · Reproducibility guide](21_REPRODUCIBILITY_GUIDE.md)
