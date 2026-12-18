# Component and architecture decisions

[Primary leaderboard, sorted within split](results/comparison.md) · [Field and language results](results/diagnostics.md) · [CPU tasks](13_COMPONENT_EXPERIMENTS.md) · [Implementation trace](RESEARCH_TO_IMPLEMENTATION_MATRIX.md)

| Task | Best measured option on that task | Closest relevant comparison | Disposition |
|---|---|---|---|
| In-grammar atomic decomposition | Local qualifier scope 1 F1 | .7692 global propagation | Reject broad use, .3529 on stress |
| Dev single reference with gold state | Latest and owner 17/19 | Flat 16/19 | Tie with simpler alternatives on validation |
| Dependency snapshots | Join and event projection 4/4 | Latest-only 2/4 | Prefer table until larger workload |
| Edit corruption | Guarded patch and guarded row 5/8 | Guarded snapshot 4/8 | Keep explicit predecessor validation |
| Strict negative controls | Reconstructive gate blocks 12/15 mutations | Cue blocks 8/15 | Three benign rejections. Insufficient |
| Dev end-to-end | R1 mean .32293 | B1 .23779 | Gain concentrated in a single project |
| Validation end-to-end | B1 .23869 | R1 .23357 | Retain B1 for research. No graph requirement |

Rounded means are descriptive. Different datasets and metrics have no global rank. [Independent follow-up](independent/DEVELOPMENT_REVIEW.md) shows three tentative stance entries lost in non-exact edits.
