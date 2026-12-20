# GuildFlow research · 17 December 2026

[RI-6 neural experiments](ri6/CONTINUATION_CHECKPOINT.md) · HOLD. Supersedes lexical candidate selection. Six matched CPU decoders, archival Gemini verification, temporal retrieval and adversarial contrasts. Baseline 3ab99a1. No billing or production changes.

[RI-6 E3 long dialogue](ri6/30_LONG_RESULTS.md) - HOLD. Frozen E3 recovered 16/38 schedule edits and changed 0/90 passive controls. Exploratory guarded aliases recovered 24/38 with no exact endpoint. Gemini 429, intent journal spent.

[RI-6 semantic transfer](ri6/28_SEMANTIC_TRANSFER_RESULTS.md) - HOLD. E2 matched 44/45 new turns but changed six reported or conditional deadlines. Both transfer batches consumed. One more Free recheck returned 429. All existing journals spent.

[RI-6 reliable semantic state tracking](ri6/00_STATUS.md) - HOLD. [Results](ri6/13_EXPERIMENT_RESULTS.md) and [continuation](ri6/25_CONTINUATION_CHECKPOINT.md).

Start with [RI-1 findings](requirement-intelligence/FINAL_REPORT.md), [review package](requirement-intelligence/ANNOTATION_GUIDELINES.md) and [experiment ledger](requirement-intelligence/EXPERIMENT_REGISTRY.md). These extend the earlier research without replacing prior results.

Latest [scope review results](SCOPE_REVIEW_RESULTS.md) cover the incomplete paired comparison, alternative segmentations, verification calls and the application review hold. The public replay includes failures and requires no API key.

Start with the [decision report](FINAL_RESEARCH_ENGINEERING_REPORT.md). The [critical review](CRITICAL_REVIEW.md) answers the 20 review questions separately for each stream. The [backlog](RESEARCH_BACKLOG.md) distinguishes further experiments from owner decisions.

## Evidence chain

1. [Baseline and limitations](BASELINE_SNAPSHOT.md), [source correspondence](METHOD_CORRESPONDENCE_MATRIX.md), [reproduction levels, exact checkouts and commands](REPRODUCTION_REPORT.md).
2. [Evaluation design](BENCHMARK_PROTOCOL.md), [annotation policy](ANNOTATION_GUIDELINES.md), [frozen authored cases](cases-v4.json), [hypotheses](HYPOTHESIS_REGISTER.md).
3. [Experiment registry](EXPERIMENT_REGISTRY.md), [first failures](FAILURE_TAXONOMY.md), [method selection](METHOD_SELECTION_REPORT.md), [integration and rollback](PRODUCTION_INTEGRATION_REPORT.md).
4. [Application status](../STATUS.md) and [test history](../testing/RESULTS.md). Keep earlier benchmark versions distinct.
5. [Groq pilot and counterexamples](LIVE_MIXED_SCOPE.md), [sanitized live results](runs/free-v1.json), [offline merge probes](runs/boundary-v1.json). The single-use allowance is consumed.
6. [Historical dataset reconciliation and paired defense analysis](HISTORICAL_RECONCILIATION.md) with [derived counts](runs/history-v1.json).

## Supplied materials

[Six PDF digests, file names and page counts](papers/inventory.json). Local extraction covered all 220 pages. Reading included the complete eight-page ReqLens text and targeted examination of the other papers' methods, evidence, tables, caveats and appendix material. Direct page renders inspected include ReqLens 2/6/8, ProMediate 2/5/8, PAIChecker 6/10, ContractNLI 4/6, AgentDojo 6/20, CaMeL 5/7/10. This is not a claim of manual line-by-line review of every appendix, transcript or figure. Each study distinguishes authors' numbers from newly measured results.

| Paper | Main transfer question |
|---|---|
| [ReqLens](papers/REQLENS_DEEP_ANALYSIS.md) | Can request support be checked before promotion? |
| [ProMediate](papers/PROMEDIATE_DEEP_ANALYSIS.md) | When should a mediator speak and how should choices be ranked? |
| [PAIChecker](papers/PAICHECKER_DEEP_ANALYSIS.md) | Which mismatch categories and verification steps transfer to signed criteria? |
| [CaMeL](papers/CAMEL_DEEP_ANALYSIS.md) | What effects remain possible when a model processes untrusted text? |
| [AgentDojo](papers/AGENTDOJO_DEEP_ANALYSIS.md) | Can the user task succeed while an unwanted outcome also occurs? |
| [ContractNLI](papers/CONTRACTNLI_DEEP_ANALYSIS.md) | How often does retrieval miss some of the evidence for a clause? |

TOEG is GuildFlow's own design. [Seed and edge study](runs/pipeline-v2.json) and [historical counterfactuals](runs/temporal-v1.json) are internal experiments. No external TOEG paper or benchmark is implied.
