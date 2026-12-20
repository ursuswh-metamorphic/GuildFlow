# Cost and timing

[Live Helium checkpoint](HELIUM_RESULTS.md) · Four calls used, 3777 tokens, 19.328 seconds excluding waits. No retry. Preserve the failed MAX_TOKENS batch and the spent journal. HOLD.

The historical 708 generations are archived. RI5 used no additional GPU session. No funds or billing changes. Two successful SDK catalog scans provide metadata, without generation token usage. Rate limits are separate from model context. Never extrapolate remaining quota from an empty peak graph.

[Measured CPU milliseconds](runtime.json) cover prediction including reference fitting and assembly, excluding data reads, scoring and module import. Latest 384-turn validation pass took 83.611 ms for nearest versus 4.05 for multi-cue. These are single local timings on three templated projects. No independent service SLA, token cost or GPU comparison follows. Retain RI4 ceilings of 12 seconds and .005 CU per discussion. Provider prices require separate approval even if latency passes.
