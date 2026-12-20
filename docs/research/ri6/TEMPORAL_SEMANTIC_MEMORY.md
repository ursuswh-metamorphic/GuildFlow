# Temporal semantic memory · M7

[Protocol](nm_protocol.md) SHA256 ccadda89f660e5a81510d85f2a9e71557f2524341e94e864176c19c3a8c0ed28 before scoring. [Code](nm_probe.py) and [all ranked references](nm_results.json). Run python -B nm_probe.py after the shared MiniLM download. Recompute metrics without loading model weights via python -B -m unittest nm_tests.

**Adaptation.** Inspected [LongMemEval retrieval](https://github.com/xiaowu0162/LongMemEval/blob/9e0b455f4ef0e2ab8f2e582289761153549043fc/src/retrieval/run_retrieval.py), [Graphiti edge definitions](https://github.com/getzep/graphiti/blob/4c32cfe993c1d9ef8f07ffa283b00cb65cec7985/graphiti_core/edges.py), [GuildFlow impact paths](../../../backend/app/intelligence/graph.py), [prior memory study](../ri5/14_TOEG_AND_MEMORY.md) and [RefPyDST retrieval](../ri3/analysis/MEMORY_REVIEW.md). Index raw events instead of generated facts. Use the latest valid revision at turn t−1 rather than a guessed date. These fixtures lack independent ingestion clocks. Compare raw and context-expanded neural queries. The previous turn is concatenated before the current one without generation. This is not reproduction of LongMemEval QA, Graphiti extraction, RefPyDST training or model-generated rewriting.

The exact prior event stream supplies identity, revision, positions and dependencies. New text queries embed speaker and current message. Texts encoded in independent batches share no attention. Only earlier row vectors can be retrieved. Every prefix gets ranked before labels select the 94 indirect turns with nonempty targets from the previously consumed 384-turn suite. Rank by maximum cosine, breaking ties by recent evidence then ascending ID. No linguistic rules. Multiple items in an event share a source vector. Cancelled items remain searchable for restoration. The algorithm supplies candidate IDs only.

| Retrieval | First target @1 | All targets @2 | Stale witness @1 | Correct, active and current @1 | Top ties |
|---|---:|---:|---:|---:|---:|
| Recency |56|68|0|55|12|
| Dense full history |21|43|49|9|10|
| Structural revision origins |31|46|43|15|7|
| Current revision |24|42|0|19|1|
| Current + creation |26|48|7|18|3|
| Same + context query |56|63|10|52|9|
| Same + .1 speaker boost |25|44|6|18|2|
| Same + TOEG dependency expansion |26|49|7|18|3|
| Same + iterative relational join |26|49|7|18|3|

Random uniform top-one expectation 15.48 hits. Graph and join maximize over own score and transitive prerequisite scores discounted by .1. Closure includes up to three nodes. Each saves the item's own witness even when expanded scoring borrows a prerequisite score. Staleness compares that witness to the latest revision, not the validity of an item or its dependency. Historical text can identify an item but cannot approve a change. The code asserts equal closures and ranks at every prefix. No deep-graph speed claim.

Context wins eight targets that recency misses and misses eight that recency gets. English 25 vs 22 of 38, Vietnamese 9 vs 10 of 19 and supplementary mixed 22 vs 24 of 37. This is consistent with salience confounding. The positive query expansion effect against isolated dense retrieval does not justify replacing simple recency as a retrieval control. The first hypothesis held weakly for carrying creation evidence, at the cost of stale support. Next consider training a contrastive reranker on separately labelled topic changes and ask for explicit ambiguity resolution before typed application. Three authored streams with correlated turns cannot establish generalization or independent significance.

765 distinct inputs, 20,168 local subword tokens, 14.10 s total CPU encoder time, 14.31 s wall time after load across nine shared arms. No provider call, payment or model training. Aggregate wall time excludes cold start. No JGA or free-running claim.
