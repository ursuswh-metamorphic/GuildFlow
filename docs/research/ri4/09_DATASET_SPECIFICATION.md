# 09 · RI-4 v1 synthetic benchmark

A dedicated dataset agent wrote and labeled 18 original fictional projects without viewing RI-4 model predictions. No humans independently reviewed these labels. Each split contains six projects, two per language group (English, Vietnamese, mixed), 34 turns in total. Each project has three speakers and five or six messages. Each ID is also its own statistical cluster. Sample projects as units, preserving all length variants and methods together. No inference about production prevalence.

## Frozen annotation policy

Use the single-event RI-3 vocabulary and [tracker](../ri3/implementations/tracker.py). Read chronologically. A request including a polite or indirect ask creates an ADD. Two separately satisfiable requests share AND and a common qualifier if present. A choice remains one OR item and an inseparable kit one BUNDLE. Copy contiguous lowercase action, object and condition including its connective. Record a deadline or exception as condition, and a quantity with its object where possible. MUST unless explicitly suggested (SHOULD) or permissive (MAY). NEG carries prohibition independently from the exception. No inferred dates, authorization or financial transactions.

Only the proposer may UPDATE qualifiers or values, REPLACE the duty or WITHDRAW it. Preserve the original zero-based turn:item identifier. UPDATE copies omitted fields, including coordination even after a sibling withdrawal. An edit clears prior stances under the inherited reducer. CONFIRM and CONTEST apply to a live proposal and record the latest stance. CLARIFY for unresolved inquiry, NOOP for unrelated observations. These labels cannot establish entailment, explicit dependency edges, actor assignment, monetary validity, or handling of arbitrary simultaneous mixed operations.

## Controls and routing

[Hashes](data/freeze.json) pin six JSONL files. Run python -B data/validate.py without optimization from RI-4. It verifies digests, disjoint project IDs, speaker names, complete operation sequences and case-folded utterances within the new corpus, label-free projection and reducer validity. The test key stays in local data/test.jsonl, excluded from Git. A checkout without the key requires the custodian for full checks and rescoring. The files share a filesystem, so separation is procedural. Never send labels, language, ID or pair to inference. Feed only speaker and message through the current turn plus the method's own state. Retire test after one locked comparison.

For CPU sensitivity, call padded(row,n) from data/validate.py on each original labeled row, then strip labels. Insert indexed temperature readings from existing speakers before the same terminal edit to reach 8, 16, 32 or 64 turns. The readings at shorter lengths are prefixes of longer sequences. Gold final states must match at all four lengths. Report terminal edits separately from JGA because NOOP padding distorts the denominator. Every short scenario ends in an edit by design, so turn position leaks information. Avoid supplying total length or exploiting it in prediction. This tests recency under repetitive benign interference. It does not separate topic complexity or realistic long negotiation, and lexically similar competing requests need a separate test.

For independent acceptance collect fresh projects. Two bilingual reviewers should label prefixes separately without provisional labels, other reviewers' decisions or model results. Use the [RI-3 blind rubric](../ri3/07_DATASET_SPECIFICATION.md) with source offsets and inherited values. A third reviewer records an independent judgment then resolves differences with rationale. Retain pre-resolution labels and measure agreement. Current exact scores are structural proxies only.

## Validation record

Before inference, python -B data/validate.py verified 18 originals and 72 padded trajectories, 34 original turns per split. No test labels were provided to architecture developers.

For a public checkout run python -B data/validate.py --public. This verifies the five available digests and both development and validation trajectories. Initial Ruff import ordering and dictionary-construction checks failed, were corrected and passed on rerun.
