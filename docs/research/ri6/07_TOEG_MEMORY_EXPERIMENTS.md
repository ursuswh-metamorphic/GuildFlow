# Equal-evidence memory probe

**Question.** Does TOEG improve projection correctness over relational versioning with identical events? Can either detect missing history just by traversing it? Compare [two implementations](mem_probe.py) on [frozen streams](bench.py). Offline only, no inference. Run python -B mem_probe.py then python -B -m unittest mem_tests in ri6. [Observed checkpoints](mem_results.json).

The relational control versions each item, indexes positions by revision and speaker and joins a dependency table. The TOEG adaptation traverses item predecessor links, speaker positions and one-hop dependencies. Each receives only the same authored events up to that turn. Ignore empty targets, count each edit including dependency changes as a revision, clear positions on revision and preserve cancellation history. Query every item’s version history (sequence, due and active state), current speaker positions, and its direct prerequisite with the same fields. No multi-hop claim.

| Exact projection vs versioned join, pooled prefixes | Dev /384 | Validation /384 |
|---|---:|---:|
| TOEG |384|384|
| No speaker positions |27|27|
| No dependency edges |9|18|
| No predecessor traversal |9|18|
| No position reset on revision |9|18|

Agreement measures equivalence on these traces, not proof that either is correct. Three language variants share event sequences. Any lasting omission invalidates every later whole projection. Large drops when deleting fields required in the answer do not measure a graph advantage. Equal counts can reflect different errors. A one-item countercheck independently asserts contradictory positions, withdrawal and reset.

**Counterexample to continuity.** At four prefixes per stream, remove the last event or second event, duplicate the last event or replace the first deadline while retaining its index. Preserve 24 clean controls. One wrong historical deadline matters even when superseded. Preflight each replay using sequence only, independently supplied event count, then count plus SHA256 of the ordered prefix. Heads are fixture metadata computed at the checkpoint before corruption.

| Guard | Clean accepted /24 | Wrong accepted /96 | Held /96 |
|---|---:|---:|---:|
| Sequence |24|48|48|
| + count |24|24|72|
| + content |24|0|96|

Sequence catches gaps and duplicates but accepts every silent truncation and rewrite. A trusted count catches truncations but still accepts every rewrite. Replaying a separately preserved original prefix against its trusted count and digest restores all 96 corrupted cases. Replaying an independently supplied bad archive with a rewritten initial due holds all 96. The source availability assumption makes recovery an upper bound. The archive checks run separately even on clean controls. A jointly stale source and head still agree. No source authentication, semantic correctness, wall-clock freshness, rollback protection or production durability is established.

**Decision.** Retain versioned joins for these queries, with independent freshness and archive integrity checks. Do not infer graph superiority from comparing richer evidence against a poorer baseline. Reconsider traversal for real multi-hop queries with matched evidence and measured cost. This oracle component probe cannot qualify free-running JGA or neural inference.
