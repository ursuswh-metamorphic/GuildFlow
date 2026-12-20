# Actor anchors under repeated edits

A speaker backs A, then B. B moves out and back to its original date. A different speaker expresses alternating positions on B. Which assent is meant depends on the question. Four synthetic probes use one common authored prefix, with zero or 122 distractors (query at turn 6 or 128). Neither delay contains evidence after the question. These are dependent retrieval checks with oracle query classes, outside the frozen benchmark.

| Resolver | Exact answers / 8 | Failure |
|---|---:|---|
| Last yes by speaker | 2 | Answers the historical question only |
| Intent plus original date equality | 4 | Repeated date misidentifies B as current and actionable |
| Intent plus revision and active stance | 8 | No failure on this fixture |

A single positive anchor loses A when the latest B assent becomes obsolete. Checking current dates cannot detect a round trip. Keep historical position events separately from current positions, indexed by speaker and revision. Demand a current stance for a withdrawal and hold an unclear request. Use this conclusion only for retrieval. Query intent was given, and the two delays do not constitute independent evidence. The revision rule assumes a complete ledger and does not prove a graph is necessary.

Run `python -B dst_anchor.py` for [raw decisions](dst_results.json). [Reference snapshots](dst_ref.py) support the main causal experiment. Tests of all six authored streams produced 768 snapshots.
