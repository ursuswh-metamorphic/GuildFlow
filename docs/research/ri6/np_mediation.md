# ProMediate · archived neural timing and bounded control replay

[ProMediate](https://aclanthology.org/2026.findings-acl.1479/) separates recognizing a need for intervention from proposing a response. The [pinned social mediator](https://github.com/microsoft/ProMediate-Eval/blob/6b4b857d1304a9f18ef100511d53f9694762f597/thoughtful_agents/models/social_mediator.py) asks for evidence of perception, emotion, reasoning or communication issues. In separate mode act evaluates when first. If true, decide_how generates thoughts, scores them concurrently and articulates the highest intrinsic motivation. We ran the actual act method against injected recorded decisions and inert options. We inspected the prompts and routing. No simulator, thought ranking, response generation or new judge ran.

## Archived predictions, failures retained

[Productive archive](../../ai/runs/remaining-comparison-v2.jsonl) and [deadlock archive](../../ai/runs/remaining-mediation-deadlock-v2.jsonl), [labels](../../ai/benchmark-v2.json), [measurements](np_results.json). Synthetic, engineering-authored. Historical Groq inference, not Gemini. Exact timing requires a validated output with the expected Boolean. These outcomes are separate from the state tracking benchmark.

| Archive | Expected | Observed | Requests | Tokens | Generation ms |
|---|---|---|---:|---:|---:|
| Productive M0 | quiet | quiet | 1 | 1381 | 3656 |
| Productive M1 | quiet | quiet | 1 | 1292 | 1375 |
| Productive M2 | quiet | quiet | 1 | 1016 | 1203 |
| Deadlock M2 | intervene | validation failure | 2 | 3028 | 3829 |

M2 timing was valid and correct on 1/2 attempts. No validated positive quality result. M0 and M1 have no matched positive here. Do not infer that selective timing is better from one quiet case. The [separate offline adapter](../../ai/runs/remaining-deadlock-offline-review.json) recovered a positive and five options. Its recorded ledger hash matches the archived JSONL rendered with Windows CRLF, while LF bytes have a different digest. The recorded human-review boundary remains important. Earlier review identifies contradictory funding wording and missing all-party commitments. No positive authority or vote follows.

## Counterexample to reusing the last decision

In a controlled sequence of independent cases, supply the corrected offline positive, then replay the negative decision on the same receiver. The pinned act method calls the how adapter on the positive only. It leaves the previous nonempty next_utterance in memory on the subsequent quiet turn. A fresh receiver on the same negative decision retains None. This isolates the method only. It does not establish that any upstream caller delivers stale speech. The caller or a per-turn adapter must clear pending output and bind it to the current context and actor before display. Failed timing also yields no advice. This is a control-flow analogue for selective verification, not a semantic classifier.

Run python -B np_replay.py PATH_TO_PINNED_social_mediator.py from ri6. The code verifies SHA-256 with LF normalization, compiles only the reviewed upstream method, never model-generated code, and regenerates [measurements](np_results.json). Python 3.12.2 standard library. Ruff passed. No live model, GPU, tools, credentials, votes or transfers.
