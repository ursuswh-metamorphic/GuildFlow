# Temporal reliability
Each message is parsed before applying the next. [Scoring](measure.py) compares predicted state against a separate oracle after each turn. The predictor receives speaker, current text and predicted memory only. [Traces](traces.jsonl) give exact events, hold, wrong siblings, state mismatch IDs and match flags. Timing fields in replay traces are zeroed. [Scores](scores.json) retain measured costs.

Across dev prefixes, B1 falls from .938 at 16 to .117 at 128. B3 is perfect through 32 but reaches only .367 at 128. It retrieves recent additions when asked for the oldest. B4 and B6 preserve 1.0 on this familiar vocabulary. Across validation all primary variants stay at zero for all four horizons. Zero decline at zero accuracy is not robustness. B6 with supplied intent still drops .383.

Delayed references recur periodically. Neither overlapping prefixes nor languages are independent trials. For a separate test with intervening edits and 122 distractions see [DST](DST.md). This isolates reference semantics, not natural 128-turn understanding.
