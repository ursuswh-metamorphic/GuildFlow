# 08 · Field edits, stale proposals and recovery

**Decision.** Keep revision and preimage checks for offline proposals. Compare sparse edits against a guarded full item. This test does not establish a winner between them.

## Research lineage

[Kim et al., SOM-DST, ACL 2020](https://aclanthology.org/2020.acl-main.53/) classify slot operations before generating updated values. Their [MIT repository](https://github.com/clovaai/som-dst) concerns MultiWOZ. We adapt selective writes to an owner-scoped candidate record and treat carryover as the default for unmentioned fields. No borrowed implementation, dataset or training run. RI-3 already preserved unrelated entries, but its [tracker](../ri3/implementations/tracker.py) demanded a complete item on UPDATE, checked changed text lexically, and lacked an explicit per-target revision precondition. [RFC 6902 sections 4.6 and 5](https://www.rfc-editor.org/rfc/rfc6902) motivate test-before-replace and failure handling. Our constrained operations have no arbitrary document paths.

## C1 · Controlled mechanism test

Run from this folder with Python 3.12 and the standard library.

~~~sh
python -B edit/ri4_patch.py
python -B -m unittest discover -s edit
~~~

[Implementation](edit/ri4_patch.py) · [224 raw payloads, resulting states and aggregates](edit/grid.json) · [Tests](edit/test_patch.py)

One synthetic thread, two distinct tentative records belonging to the same speaker, one dependency A → B. The task moves A's deadline from Fri to Mon. The fixture deliberately lacks real dates or signed terms. Seven reducers receive the same intended edit across eight conditions. These comprise clean, accidental corruption in B, qualifier corruption on A during regeneration, wrong new value, stale revision, wrong asserted old value, inherited wrong qualifier, and a coherent but wrong proposal for B. Stale and wrong-preimage messages should leave both records unchanged for review. Others should yield the clean requested state. Faults act only on the fields emitted by each representation. Full rewrites get perfect source regeneration unless explicitly faulted, so they can restore a corrupted prior qualifier. The stale and preimage faults are invisible without a guard. The initial comparison consequently mixes representation and validation effects. To address that confound, two matched controls apply identical preconditions to full and row proposals.

| Representation | Exact after edit /8 | B preserved /8 | Exact at end /8 | Wrong state turns at 8, 16, 32, 64 |
|---|---:|---:|---:|---|
| Full snapshot | 2 | 6 | 6 | 44, 92, 188, 380 |
| Whole item | 3 | 7 | 7 | 36, 76, 156, 316 |
| Sparse patch | 3 | 7 | 7 | 36, 76, 156, 316 |
| Patch + old value | 4 | 7 | 7 | 29, 61, 125, 253 |
| Patch + old value and revision | 5 | 7 | 7 | 22, 46, 94, 190 |
| Whole item + same guard | 5 | 7 | 7 | 22, 46, 94, 190 |
| Full snapshot + same guard | 4 | 6 | 6 | 30, 62, 126, 254 |

Each length consists of an edit, length minus two known idle events and an external trusted restatement of A. Wrong state turns sum across eight conditions. The analytic idle carryover holds the post-edit state constant. The final restatement is an oracle recovery bound, never inferred by the system. Of three initially wrong guarded patch cases, it repairs two. Fixing A cannot undo a mistaken change to B. The linear growth measures exposure to an uncorrected error, not model sensitivity to history length. This is a fixed corruption grid, not 224 independent dialogues. No population intervals, learned accuracy, token costs or end-to-end conclusions follow.

## C2 · Counterexample and design limits

The two matched guarded item strategies tie but fail differently. Sparsity prevents hallucinating a new condition during regeneration, yet preserves a bad inherited one. Both accept a plausible wrong new value and a wrong live target owned by the same speaker. Reference verification and source entailment remain necessary. Reattaching an observed authoritative restatement is a separate operation that must not silently rewrite historical snapshots.

The guarded patch stages all writes in a private copy, checks each field against the same original revision and old value, forbids duplicate fields per ID, and increments each touched revision once per accepted group. Changing Fri → Mon → Fri proves why checking only the current value permits stale replay. Four tests passed including rollback, scope of allowed fields, actor mismatch, ABA, multi-field writes and grid size. Initial Ruff checks flagged import order and dict syntax. After cleanup both Ruff check and format succeeded in edit/.

This reducer assumes a trusted local thread and actor identity. It does not bind a response to a source, validate calendar or quantity semantics, enforce database concurrency, or protect against unrelated malicious whole-state bodies. A future experiment should vary prior corruption frequency independently of decoder corruption, require explicit change sets for all controls and compare checked patches with checked regeneration on unseen natural edits. Never expose these experimental comparators to governance, payments or signed state.
