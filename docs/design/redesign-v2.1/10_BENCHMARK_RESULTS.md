# Paired browser results

[Baseline](benchmarks/base-workflow.json) and [final](benchmarks/after-workflow.json) use the [same six client reads](04_EXPERIMENTAL_PROTOCOL.md). Each pair reached the specified disclosure. The harness counts the known click path it executed, excluding setup, reversing the comparison and Escape. This is not unconstrained navigation.

| CSS px | Successful V2 / V2.1 | Clicks | Automation ms | Landing LCP ms |
|---:|---|---|---|---|
| 1440 | 6 / 6 | 12 → 12 | 752 → 809 | 444 → 636 |
| 1024 | 6 / 6 | 12 → 12 | 371 → 490 | 164 → 180 |
| 768 | 6 / 6 | 18 → 12 | 502 → 395 | 148 → 176 |
| 390 | 6 / 6 | 18 → 12 | 535 → 437 | 152 → 172 |
| 320 | 6 / 6 | 18 → 12 | 493 → 401 | 156 → 164 |
| Total | 30 / 30 | 78 → 60 | 2653 → 2532 | — |

The compact controls eliminate one menu step per small-width read. This saves 18 of 54 clicks (33.3%) there and 18 of 78 (23.1%) overall. No transaction confirmation is part of that saving. Forced paths had no observed wrong turns. Human discovery, time, comprehension and error rates remain unknown. Round 3 took 2716 ms, [round 4](benchmarks/round4-workflow.json) 2876 and [round 5](benchmarks/round5-workflow.json) 2630. CPU contention varied between runs. There is no consistent timing gain.

[Landing baseline](benchmarks/base.json) and [final](benchmarks/after.json) show CLS 0 throughout. Encoded JS and CSS grew 235,153 → 238,900 bytes (+3,747, 1.59%). Decoded JS grew 13,013 bytes and CSS 1,629 bytes. The additional interface and checks share the client entry point. There is no new runtime dependency. The single observed LCP increased at every width, most at the first cold 1440 run. Profile repeated cold and warm loads before claiming performance parity. Do not infer field performance.

## Screens and traces

[Before menu](screenshots/base/client-home-390.png) · [after shortcuts](screenshots/after/client-home-390.png) · [history before](screenshots/base/comparison-1440.png) · [after](screenshots/after/comparison-1440.png) · [signed comparison](screenshots/stress/terms-390.png) · [clarification](screenshots/stress/questions-390.png) · [case before](screenshots/base/resolver-320.png) · [split](screenshots/after/preview-320.png). [V2 trace](screenshots/base/client.zip) and [V2.1 trace](screenshots/after/client.zip) are synthetic client sessions. Open with the local Playwright trace viewer.

The client fixture rejects RPC preparation, the contributor bridge runs against isolated PostgreSQL and the resolver fixture asserts the exact intent before refusing it. These are separate checks. No complete customer project, cash payment, live model or successful browser-wallet round trip is claimed.

The paired run above preceded a CSS-only link underline. The [additional landing replay](benchmarks/final.json) measured 238,905 bytes (+1.60% versus V2), CLS 0 and LCP 468/164/148/148/140 ms from largest to smallest viewport. This variability limits any inference about speed.
