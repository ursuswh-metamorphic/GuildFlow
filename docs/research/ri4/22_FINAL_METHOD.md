# Research reference remains B1

[Pre-test decision](test-lock.json) at [958945d](https://github.com/ursuswh-metamorphic/GuildFlow/commit/958945dbd57dbab595815d9ccf2306e4ad06fa31). The winner uses the [RI3 Compact prompt](../ri3/prompts/compact.txt), four fixed examples, full prefix and live map, a single Qwen completion, declarative operation and complete item, local ownership, literal and structural checks, then selective state replacement. This is the original reference re-evaluated on new projects. No RI-4 model established an improvement worthy of replacement.

## Why this combination

All four shortlisted systems yielded 5/34 exact validation states. B1 had 0.30769 item F1 and .40909 delta F1. R1 had .29630 and .40000. Both solved one of eleven corrections. R1 found one more target but did not translate that gain into more exact states. B0 and H1 retained more conditions, 6/13 versus 4/13, yet failed every correction. Mean score therefore favors B1 narrowly, not on every axis. [Project resampling](results/val-vs-B1.json) includes zero. The held-out comparison evaluates the previously chosen reference. It does not rerank systems.

- Retain compact structured output and its demonstrations as a reproducible baseline. Earlier zero-shot ablation and C0/C2 format collapse show the importance of measuring parse failures. No claim of an optimal encoding.
- Keep whole history only for these short tasks. Prefix-free production behavior has not been validated. A compact active map excludes much raw history but fails when the originating item is missing.
- Preserve exact provenance checks as minimum rejection rules. Their utility includes safety cases, not a guarantee of better JGA or semantic fidelity. Require explicit review of ambiguous changes.
- Preserve unrelated entries. In-memory reassignment alone cannot preserve historical dissent. Never expose this reducer as authoritative. An append-only, revision-bound record is a proposed safeguard distinct from the selected inference model.

The [ablation](17_ABLATION_STUDY.md) finds no consistent gain from sparse regeneration, graph bonuses or extra vetoes. The [independent dev review](independent/DEVELOPMENT_REVIEW.md) explains why a handwritten pointer did not justify deployment. No external alignment model, LLM calls for arbitration, vector store, voting, payment, delegation, settlement or product mutation was added.
