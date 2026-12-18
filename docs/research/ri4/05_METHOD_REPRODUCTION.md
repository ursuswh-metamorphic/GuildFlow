# Reproduction scope

RI-4 reuses the actual RI-3 tracker, Compact model calls, prompts, greedy generation and scorer, and replays archived development/validation predictions. [Independent replay](independent/check.py) reimplements oracle interventions. [Graph probe](graph/probe.py) uses GuildFlow traversal. These are internal component reproductions.

The [pinned upstream audit](../REPRODUCTION_REPORT.md), [RI-2 source runs](../ri2/REPRODUCTION.md) and [RI-3 component results](../ri3/03_METHOD_REPRODUCTION.md) document earlier checkpoint, evaluator, schema conversion, delta and diversity experiments. No new full end-to-end reproduction of the external paper systems occurred in RI-4. The [matrix](RESEARCH_TO_IMPLEMENTATION_MATRIX.md) identifies independent adaptations. No external upstream source, weights or original datasets are redistributed.

Original model evaluation would need compatible legacy runtimes and training assets, access to author systems or model APIs, independent annotation and dataset-specific licensing. The authorized inference target is pinned Qwen only. No new Azure, paid API or external judge invocation. Compare like units only. Model inference, annotated oracle replay and deterministic fault injection answer distinct questions.
