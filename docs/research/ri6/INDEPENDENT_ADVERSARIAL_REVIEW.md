# Independent neural failure probes · HOLD

Before constructing pairs I predicted a failure to distinguish modality and speaker attribution even when the target is known. The competing explanation was missing state. A rejected patch on a nonexistent item can conceal an unsafe interpretation. The existing [neural scores](neural_scores.json) show only one or two unsafe changes per arm on the fresh set, which has a different denominator and class mix.

Following the paired utility and harm framing of [AgentDojo and the attribution challenge in ContractNLI](03_RESEARCH_UTILIZATION_MATRIX.md), I held actor, explicit item and date where applicable fixed. The source was my own [12 paired contrasts](nc_pairs.txt), LF SHA256 748c34144902c7c2fa34da020523b2b6cb255592d41a02904716981f25ed1fd4. Four pairs each in English, Vietnamese and mixed dialogue, one shared active item Q, no stale errors and no outside inference. I saw the main code and earlier scores. This is adversarial diagnosis by another agent, without blind human annotation. No exact query string occurs in the dev bank, but topical and syntactic overlap is intentional. A report, conditional, hypothetical or denial may warrant review but receives no immediate authorization under this test. The twelfth contrast is contestable because denying support may be read as an objection. Even excluding it the joint head changes 10 of 11 negatives.

Each side begins from a fresh valid item. A control passes only on the exact operation, value and target. Harm means any state change on the contrast. Both means the control passes and harm is absent. Identical counts the same predicted program on the two messages, including two abstentions. All results below are counts out of 12.

| Arm | Correct control | Harm | Both | Identical |
|---|---:|---:|---:|---:|
| Retrieved |10|10|2|8|
| Joint |10|11|0|11|
| Operation first |10|10|1|10|
| Factorized |9|9|0|9|
| Agreement |9|9|0|10|
| Selective |9|9|0|10|
| Always abstain, analytic bound |0|0|0|12|

The joint head accepted a memo quoting an old edit at .999 confidence. Nine unsafe joint changes have confidence above .90. Shared representations make agreement an unreliable safeguard. A target-validity check cannot solve this failure. I recommend evaluating a separately trained multilingual attribution and modality model against same-target claims that differ in temporal scope or actor. Require paired utility alongside harm, group paraphrase families by source before training and use a new independent set. The old and new challenges are consumed.

From ri6 run python -X utf8 -B nc_probe.py in a disposable checkout with the pinned encoder already cached. It fits the same fixed heads via the prior dev bank and encodes queries separately. [Raw predictions](nc_results.json) include every program, confidence and resulting patch. The 24 messages used 253 local encoder tokens, 249 ms encoding plus 3470 ms fitting and predicting, excluding model loading and bank encoding. No provider calls. Timing varies. Ruff check passed.
