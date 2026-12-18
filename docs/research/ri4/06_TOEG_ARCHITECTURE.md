# 06 · Temporal obligation and evidence graph

## Audit of GuildFlow at ea758e8

[Architecture](../../ai/ARCHITECTURE.md) describes a minimal graph per analysis. [Model](../../../backend/app/intelligence/models.py) stores JSONB. [Context](../../../backend/app/intelligence/context.py) checks chain version and signed manifest binding, assigns source IDs and links milestones, tasks, participants, evidence and advisory votes. Observation uses row creation when available or an empty string. Signed effective time is a chain block locator. Neither field supports inventing a wall-clock date.

[Schema](../../../backend/app/intelligence/schemas.py) uses local R-number IDs, statements, citations and uncertainties. Its four relation kinds include DEPENDS_ON. A local ID cannot serve as an enduring requirement key across analyses. [Policy](../../../backend/app/intelligence/policy.py) checks exact source substrings, signed scope citations, relation endpoints and grounding coverage. It rejects execution. Endpoint existence cannot prove dependency truth. [Service](../../../backend/app/intelligence/service.py) projects away repeated edges during extraction, computes impacts after grounding and sets human review, leaving accepted obligations empty.

[Graph](../../../backend/app/intelligence/graph.py) copies structural links and adds citation and relation edges with MODEL_CANDIDATE provenance. Both candidate times are null. Contrary to the BFS docstring, the inversion of a model DEPENDS_ON occurs in candidate_graph, not in the context builder. Traversal uses prerequisite → dependent. Sorted BFS visits each ID once, rejecting unknown IDs and returning a shortest witness. It does not filter by timestamp, support, provenance or approved status. A candidate path is a reason to inspect a possible impact. Reading it as an accepted obligation would breach the trust boundary.

## Mechanisms under test

[Zep §2](https://arxiv.org/pdf/2501.13956) distinguishes transaction times from validity intervals, uses episode provenance and invalidates overlapping contradictory facts. [Graphiti](https://github.com/getzep/graphiti) lists Apache-2.0. The paper evaluates DMR and LongMemEval. [LongMemEval](https://arxiv.org/abs/2410.10813) studies temporal retrieval and updates over sessions. Its [MIT implementation](https://github.com/xiaowu0162/LongMemEval) links separate [data](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned). No inference of dataset licensing from code. No external assets were copied, no database or upstream model was run.

Adapt observation-order history and as-of queries. Defer learned edge invalidation and consolidation because an objection can coexist with the original proposal. Never let a later speaker erase signed facts. The probe has no effective timestamps. It uses synthetic turn indices and stable keys with increasing local revisions. It compares immutable tuples projected into current edges against relational joins and overwritten state. It exercises the actual GuildFlow BFS function. This is an isolated mechanism test, not a replication of either paper's benchmark.

## Controlled two-hop probe

[Code](graph/probe.py) and [saved query targets, answers and timings](graph/measurements.json). Two chains exchange prerequisites after turn six. Ask for the exact set of dependents two steps from each root at turn six and at the end. Revisions of an unrelated key pad the same task to 8, 16, 32 and 64 observations. Final-state access during historical retrieval is an intentional leakage control. The corrupted stream retains one old prerequisite on the final exchange, simulating a prediction error. No learned predictor or held-out data. The four lengths repeat one topology, so the effective sample size is one scenario. No confidence interval or language claim.

| Method | Clean exact per length | Corrupt exact per length | Clean µs/query at 64 | Stored bytes at 64 |
|---|---:|---:|---:|---:|
| Versioned flat two joins | 4/4 | 2/4 | 4.574 | 941 |
| Mutable latest BFS | 2/4 | 0/4 | 8.241 | 100 |
| Event history with as-of BFS | 4/4 | 2/4 | 11.579 | 941 |
| Same history ignoring cutoff | 2/4 | 0/4 | 11.023 | 941 |
| Same history without dependencies | 0/4 | 0/4 | 7.216 | 941 |

Sequential median over five blocks of 200 four-query batches. Compact JSON payload bytes exclude temporary indices. Latest-only compaction is outside retrieval timing. BFS rebuilds adjacency and supplies witnesses, the specialized join only returns IDs. With R revisions and V active keys the join scans O(R + V). BFS adds sorted adjacency traversal and witness copying, potentially quadratic on long chains. Only four edges are active here. Larger variable-depth workloads could favor cached adjacency.

The corrupt snapshot assigns both dependents to one root and none to the other. One wrong edge therefore breaks both final answers. With time filtering, earlier answers survive. Without it, the error contaminates earlier answers as well. Removing all prerequisites guarantees failure by task construction. This establishes the value of preserving dependency information for this query, not graph superiority or an improvement in natural-language tracking. Retain versioned flat fields by default. Use existing BFS on a scoped snapshot when variable-depth impact witnesses are needed. Evaluate candidate and authoritative paths separately.

## Replay

From repository root run python -B docs/research/ri4/graph/probe.py. The --save flag regenerates machine-specific timings. During development the first assertion expected a partial match on polluted latest-only output. Inspection showed neither set is exactly correct. The expected count was corrected before recording. Two Ruff dictionary-literal warnings were fixed. Final Ruff check and all 40 mode × length × corruption assertions passed. Before future integration bind keys to project, thread and agreement version, append revisions with source, speaker and expected predecessor, and query only the prefix observed by the caller. Retain unknown effective dates as unknown. No product code was changed.
