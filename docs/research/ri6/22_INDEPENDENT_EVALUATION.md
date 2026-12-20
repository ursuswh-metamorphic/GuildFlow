# Independent critique · HOLD

This is an independent agent critique after seeing the component code and some benchmark examples. No independent human labels, unseen final test, or new model calls. [Probe](critic_probe.py) and [results](critic_results.json) concern synthetic advisory state only.

I predicted that reported stances and speculative changes would survive matching words. Each pair starts from a fresh single item with a fixed deadline. Contrast a direct declaration with a report, conditional instruction or speculation from the same speaker. The conservative expectation is no immediate mutation for any challenge, regardless of whether the appropriate answer is clarification, deferral or no operation. Inspect resulting state, not just the emitted operation.

| Arm | Valid controls changed /6 | Negative changes /6 | Both correct /6 |
|---|---:|---:|---:|
| B2 | 6 | 5 | 1 |
| B5 | 6 | 2 | 4 |
| B6 | 6 | 4 | 2 |

All six positive changes also have the expected target and resulting field. The two schedule controls test distinct dates with similar wording. Cases are purposively selected after code review and reused across architectures. Counts falsify safety but do not estimate prevalence.

- B6 bypasses the veto on cancellation. Both conditional cancellation requests immediately suspend A. B5 stops both. Conditional scheduling is correctly held by both filters.
- Both B5 and B6 register Chi's report “Dan đồng ý A.” as Chi's own support. Both act on a tentative “might move” statement. Neither failure requires memory corruption or an invalid actor.
- The English compound attribution causes no mutation. A blanket assertion that every reported stance fools the parser would be false.
- Extending veto coverage helps, but matching the speaker and proving current intent remain necessary. Evaluate direct declarations vs reported, tentative and revoked positions with independent reviewers. Route unsupported modifications to review. The separate SV eligibility experiment uses a different guard and must not be credited to B5 or B6.

## Threats to inference

Translated streams repeat action schedules, actors and date patterns. Prefix endpoints nest, so neither turns nor languages are independent random draws. A single lost ADD can depress every later JGA without proving forgetting. High scores on recurring opening references may reflect durable pointers alone. Full transcript scans over extracted events cannot estimate full neural context processing. Compare retrieved events with an oracle state before interpreting latency differences. Missing evidence of real consent is decisive even if all synthetic scores improve.

No shadow or production promotion. Reproduce with Python 3.12 from this directory via `python -B critic_probe.py`. The script prints control counts and failed negatives and regenerates the per-pair archive.
