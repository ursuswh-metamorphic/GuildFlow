# RI-6 synthetic dialogue fixture

Run `python -B bench.py` to check the six stream lengths and absence of exact cross-split utterance overlap. Frozen SHA-256 over UTF-8 compact JSON of list(streams()) with unescaped Unicode is `31088ddadde3fe51c80c9cd824a0961b986851bb4f398d3dbb2928eb8789469b`.

## Sampling unit

Each split contains one authored scenario translated into English, Vietnamese and code-switching variants. Use prefixes ending at turns 16, 32, 64 and 128. They overlap, so never count these as 24 independent samples. The six streams have 768 turns in total and 864 atomic labels. No independent test set or human adjudication is provided.

Development uses digital product features. Validation uses event and film production. Different templates, ordering, initial identity, objection and withdrawal patterns prevent exact surface-template reuse across splits. The action ontology, speaker names, identifier schedule, ISO format, recurring 16-turn rhythm and structure still leak regularities. No training. Do not select retrieval or parsing rules by inspecting validation text or exploit block offsets. The translated streams test representation sensitivity with semantics held fixed. They provide weak evidence about broader natural dialogue.

## Contract

Each stream contains split, language and ordered triples of speaker, utterance and reference events. Supply only observed actor and text to semantic inference. Score after prediction. Oracle memory experiments may supply event triples explicitly, and must be reported separately. No incomplete input is encoded in the gold sequences. Missing revisions and damaged memory are intervention conditions for the scorer.

Events are ordered string triples of operation, target ID and value. Only Ari edits the draft. ADD creates a new ID with a literal due date. UPDATE supersedes that deadline even when restoring an older date. DEPEND records the prerequisite ID in the value field on the dependent item. CANCEL and RESTORE suspend and reactivate that item. Each edit advances its revision and clears its positions. CONFIRM and REJECT represent personal advisory stances on the current revision. WITHDRAW removes the speaker’s own stance. None grants contractual authority. CLARIFY for unclear references and NOOP for quotations, non-author edits or absent decisions leave state unchanged. Unused fields are empty strings. Scope here means inclusion, exclusion and dependency of named deliverables. There is no clause-level free-form rewrite or real signed agreement.

## Checks and blind spots

Manual script replay in Python confirmed that each ADD creates a fresh ID, all target and dependency IDs resolve, and all withdrawals have a live stance. Each language has 144 labels per split. Both have 16 ADD, 24 UPDATE, 20 CONFIRM, 24 NOOP and eight each of DEPEND, CANCEL, RESTORE and CLARIFY. Development has 20 REJECT and eight WITHDRAW. Validation has 16 REJECT and 12 WITHDRAW.

A pronoun may refer to the latest speaker-specific stance, cancellation or project-opening item after many intervening topics. Repeating this final probe can itself refresh the older item in memory. A simple tracker retaining the first ID and last speaker events may therefore rival graph retrieval. Try changing opening identity order and removing intermediate reminders in a future independent dataset before making a long-memory claim.
