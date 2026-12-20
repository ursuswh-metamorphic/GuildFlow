# What actually ran

Start with [pinned sources and licenses](../REPRODUCTION_REPORT.md), [RI2 benchmark and environment record](../ri2/REPRODUCTION.md), [RI3 checkpoint and evaluator runs](../ri3/03_METHOD_REPRODUCTION.md) and [RI4 mechanism ledger](../ri4/RESEARCH_COMPONENT_REGISTRY.md). The current audit ingested all 424 tracked files of docs/ai and four research directories, 260299 lines, via [inventory](inventory.json), with targeted reading and separate specialist reviews. This is not a fresh line-by-line reading of every paper, appendix or repository. No full published result or numerical equivalence is claimed.

| Work | RI5 reproduction level | Evidence and missing test |
|---|---|---|
| ReqLens, OpenIE6 | Component reproduction | [Pinned executions](extraction/upstream.json), [paths and license](09_REQUIREMENT_EXTRACTION.md). Stub index and supplied coordinates. No source-model accuracy or Azure service. |
| Claimify, Dense X / Propositionizer | Concept adaptation | Eligibility and self-contained arguments on 18 authored messages. Earlier FLAN inference separately measured in RI3. No full factuality evaluator or independent equivalence review. |
| SOM-DST, FnCTOD, RefPyDST, GCA | Concept adaptation | [Revision experiment](12_SEMANTIC_EDITING.md) supplies the operation and pointer. No MultiWOZ-trained generator or GCA implementation. Do not transfer author scores. |
| LongMemEval, Zep | Concept adaptation | [Source audit](14_TOEG_AND_MEMORY.md), effective-time probes. No native QA evaluation or memory service. |
| Event log, version join, TOEG-like links | Independent reimplementation | Identical history, edge removal and false composite descriptions. No inference of dependencies. |
| ContractNLI, JSONSchemaBench | Concept adaptation | [Paired contrast](13_SEMANTIC_VERIFICATION.md), shape versus a changed condition. No trained entailment model or decoder coverage suite. |
| AgentDojo, CaMeL, ProMediate | Concept adaptation | [Security study](22_SECURITY_EVALUATION.md). Utility, authority provenance and dissent. No official attacks, interpreter or negotiation evaluation. |
| GuildFlow RI4 | Internal component replay | [Twelve public commands](02_PREVIOUS_RESEARCH_AUDIT.md) without private labels. |

Where an original checkpoint, dataset right, official runner, supplementary review or comparable score is absent it remains unverified. Before porting a model, recheck immutable revision and weight/data licenses, run the official evaluator on its original split, and report the difference from the paper in that metric. A source checksum and a heuristic gain do not fill that gap.
