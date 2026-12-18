# 14 · Debate and independent controls

Seven subagents worked in three worktrees, reusing a workspace only after the first agent finished. They are not independent human reviewers. The orchestrator manages [the registry](results/registry.json).

- E (data) challenged repeated templates. After finding an identical operation sequence the author replaced one test pair before freeze. The team retained the position-only score. See [corpus](07_DATASET_SPECIFICATION.md).
- B (tracking) challenged owner masking and sentinel deletion. [Five tests](implementations/test_tracker.py) demonstrate that typed values do not grant authority. Reset on invalid events can conceal persistence.
- C (retrieval) tested the critique with four new wrong-entity references. All four fooled both E7 and its learned gate. I reran rankings under a two-view rule requiring both unrestricted within-thread ranking and eligible ranking to return the same ID. [Post-hoc results](analysis/contrast.json) rejected three attacks but reduced benign hits from 20/20 to 14/20. Keep as a risk diagnostic.
- A (extraction) challenged decomposition before selection with [actual generations](analysis/atom.md). One question became an invented answer. Reject blanket question suppression because indirect requests and stance also occur in questions.
- D (generation) challenged syntactic constraints with [semantic mutations](analysis/schema_review.md). Strict duplicate-key rejection is applied before schema checks. Legal transitions can still be false.
- F (security) independently injected stale, misrouted and semantically false responses. The schema agent independently replicated the risk on developer examples. See [controls](implementations/TRACKER_REVIEW.md).
- G (independent review) challenged JGA with [controlled errors](analysis/review.md). Both early and late omissions matched 31/37 events, yet state accuracy ranged from 6 to 30 correct. Removing all clarifications still got 37/37 states. Delta, changed-state, clarification and exact snapshots are therefore separate.

A dedicated seventh agent then tested response binding independently of the tracker author. [Fault injection](analysis/boundary.md) shows that a correct local ID is insufficient if the response comes from a different request. Independence of model families or human review is not claimed.
