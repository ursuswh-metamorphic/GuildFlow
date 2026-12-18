# 19 · Retain compact as a research reference

[Lock](configs/lock.json) at [df6d09e](https://github.com/ursuswh-metamorphic/GuildFlow/commit/df6d09e5fe2c706cc715be4040dca4503c77b517). The best validation mean was .196027 for compact, followed by flatdemo .156157, direct .120720 and gate .119120. Direct had the best validation item F1 (.13333) and JGA (.16216). Compact won because its exact delta F1 was .35294. This choice depends on the predeclared weights. Do not change them to fit test outcomes.

## What to retain and why

1. Supply prior speaker-tagged messages, the current turn and live tentative entries within a single discussion. The current-only control lacks referents and failed to match any dev item. Even with history, compact got just 19/36 targets on test. No claim about unbounded context.
2. Use one greedy Qwen3-8B NF4 call with a leading bracket, four fixed demonstrations and [eight operation codes](prompts/compact.txt). Require six typed fields per item and a prior ID for edits or stances. In [development](results/dev.md), removing examples cost .400 F1. The representation, instructions and examples changed together versus direct, so the format effect alone remains unknown.
3. [Decode](implementations/compact.py) arrays strictly. Reject malformed shapes. Flat recovery let in extra unmatched items. Apply [typed and lexical checks](implementations/tracker.py) before recording any tentative edit. On the frozen compact test stream disabling lexical checks reduced F1 from .36735 to .33962. The checks still accept polarity errors. Preserve source turn associations for inspection and require a human to resolve meaning.
4. Preserve unaffected IDs and leave state unchanged on invalid proposals. Replaying compact with reset gave .18085 JGA versus .35106 with selective persistence. This comparison holds proposals fixed. Track invalid events independently from silence. No model request is a command or an authorization.

## What to leave out

The [screen](12_HYBRID_EXPERIMENTS.md) found no gain from the selection hint. Staged restricted operation decoding led development but collapsed on validation. Lexical example ranking helped flat on development without improving JGA. The CPU propositionizer produced unsupported text. Owner filtering and retrieval under privileged history failed adversarial substitutions. None merits an extra stage here. The combination is a single learned prediction with deterministic tracking and inspection. Cross-context binding remains a separate security requirement before any future integration. No stacking or paper-wide reproduction claim.

The next discriminating comparison is a matched-example compact versus verbose prompt with the same examples, output grammar budget, active IDs and field policy. Independently vary explicit old-value and replacement-value slots. Use fresh discussions and score both edit turns and subsequent survival of unrelated requirements.
