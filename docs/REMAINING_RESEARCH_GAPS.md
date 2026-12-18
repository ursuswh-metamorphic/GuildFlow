# What remains outside the product · 18 December 2026

The [RI-1 findings](research/requirement-intelligence/FINAL_REPORT.md), [experiment registry](research/requirement-intelligence/EXPERIMENT_REGISTRY.md), [errors](research/requirement-intelligence/ERROR_ANALYSIS.md) and [selection decision](research/requirement-intelligence/METHOD_SELECTION.md) remain unchanged. No model requests, new data disclosures, live benchmark or research promotion occurred in this sprint. The following items are RESEARCH_BLOCKED for automatic use. None blocks the human-led MVP.

| Question | Evidence, cause and user impact | Required next evidence |
|---|---|---|
| Multi-turn extraction and dialogue state | SHOP04 retains a superseded instruction. A global reset can instead lose unaffected requests. | Independently annotate per-turn references, partial withdrawals and preserved work, then test unseen dialogues. |
| Semantic decomposition | SHOP01 merges wrapping and printing. AD6 discourse F1 was .237 and semantic F1 remains unmeasured. Literal overlap can mask missing actions. | Blind predicate and object adjudication by two reviewers across domains, including shared verbs and coordinated noun phrases. |
| Independent completeness | The same model or parser can reproduce the first omission. A second pass is weak evidence of independence. | Freeze independent inventories and held-out negative controls. Measure missed actions and unsupported additions separately. |
| Contractual scope | Best validation macro-F1 was .514 against the .80 threshold. A joint label can conceal a conflict in one subrequest. | Per-action signed support and counterevidence, calibrated abstention and unseen scope labels. |
| Evidence retrieval | BOOK10 and OPS02 lack exact overlap with counterevidence. Top-k can omit a restriction. | Measure recall of all required spans, including exceptions and paraphrases. Retain complete short signed context. |
| ReqLens fidelity | [Adaptation record](research/requirement-intelligence/REQLENS_FAITHFUL_ADAPTATION.md) distinguishes structural reuse from the original learned components. | Reproduce original dependencies, splits and quality separately before claiming equivalence. |
| ProMediate and negotiation quality | Scripted options, preference history and productive silence exercise control flow. They cannot establish participant satisfaction or true consensus. | Independent participant study, intervention timing, disagreement and utility labels with consent. |

Production preserves exact quotes, signed versions and manually submitted statements. Missing or uncertain model output leaves the discussion and ordinary proposal forms available. A human wording review appends a separate event. A stale analysis cannot establish fresh authority. Model output cannot sign, vote, alter escrow or execute a transaction. Functional tests use explicit fixtures and give no estimate of model accuracy.
