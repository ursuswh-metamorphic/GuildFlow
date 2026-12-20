# RI5 · Gemini Helium live microprobe

**HOLD.** Four generation dispatches, three complete JSON responses, one truncated. No retry, fallback, billing change, credit purchase, Colab or other model. The owner confirmed Free Tier. The service returned gemini-helium through google-genai 3.12.0. The response metadata does not independently certify billing status, quota or cash charges. Only authored synthetic text and output constraints were sent. No project histories, private test labels or answer keys.

[Protocol](live_protocol.md) · [smoke, first case](pilot.json) · [three batches](batches.json) · [screened response journal](helium.json) · [offline replay](replay_helium.py). Cases and labels fixed before dispatch at 005f1e2. The operator used local safety limits described in [setup](03_GEMINI_PROVIDER_SETUP.md). The pilot reused the verified smoke via SQLite. Repeated console output for that cache hit counts once.

| Call | Ordered exact | Finish | Input | Thinking | Visible | Total | ms |
|---|---:|---|---:|---:|---:|---:|---:|
| Smoke | 1/1 | STOP | 309 | 179 | 18 | 506 | 9500 |
| Named | 7/7 | STOP | 393 | 441 | 37 | 871 | 2625 |
| Numeric strings | 7/7 | STOP | 404 | 458 | 34 | 896 | 2719 |
| Component questions | 0/10 | MAX_TOKENS | 480 | 975 | 49 | 1504 | 4484 |
| Total | Separate tasks | 3/4 valid | 1586 | 2053 | 138 | 3777 | 19328 |

The named and numeric arms agree on all seven shared utterances. Both correctly order UPDATE before ADD on a mixed-language request. A single batch per arm cannot establish equivalence. No standalone operation success demonstrates target eligibility, preservation or multi-turn JGA. No locked split was opened.

## Failure analysis

Thinking plus visible output exhausted 1024 on call four. The final verb was cut mid-string. Python rejected the entire document and the driver stopped. The frozen rule scores all ten as wrong. This is a single correlated delivery failure. It gives no estimate of ten separate semantic failures. The first nine arrays appear closed, but carry no primary credit. One uses “by dusk” where the key says “dusk”, a boundary ambiguity for human review. Do not silently change labels, salvage the prefix or infer a capability ceiling.

The next controlled contrast should replay the identical ten-question batch with a larger output allowance while keeping other settings fixed, then partition at a fixed allowance to distinguish batch fragility. Score completion, exact fields and semantic review separately and retain the failed run. Use a fresh protocol and journal, preserve this four-call ceiling, and verify project limits first. No production integration.

## Evidence check

PowerShell run.ps1 smoke succeeded. run.ps1 pilot stopped on invalid JSON. score_live.py read the journal locally. replay_helium.py verifies the four request hashes, model ID, schema, gold comparisons and the malformed cap event. The journal rows are [index, request digest, status, latency ms, raw response, usage, correct, expected]. Digests cover request specs, not credentials, labels or the timestamp. Response timings exclude deliberate waits, discovery and SDK startup. Three groups of 17, 8 and 3 tests passed. See [reproduction](26_REPRODUCIBILITY_GUIDE.md).
