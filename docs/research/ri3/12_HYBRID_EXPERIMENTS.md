# 12 · Controlled combinations

See [development](results/dev.md) and [validation](results/val.md). The initial verbose direct system and selection-first variant share a predicted-state reducer. Selection alone repeats failures when a legal-looking operation cannot be attached to a live ID. This motivated a shorter encoding and demonstrations. All experiments are advisory.

| Combination | Dev item F1 | Delta F1 | JGA | Decision |
|---|---:|---:|---:|---|
| Direct JSON and lexical reducer | .133 | .074 | .061 | Retain historical comparator |
| Reversible selection hint then direct | .133 | .074 | .061 | Extra pass did not help |
| Compact array without demos | 0 | .188 | .061 | Reject |
| Compact with four demonstrations | .400 | .500 | .242 | Validate as a matched alternative |
| Restricted op then compact arguments | .571 | .545 | .333 | Validate highest dev mean |
| Compact plus flat argument support | .348 | .458 | .242 | Greater acceptance did not help |
| Flat plus retrieved demonstrations | .500 | .542 | .242 | Validate runner-up |
| Flat plus contextual reference hint | .400 | .417 | .242 | Extra cost without state gain |

The factor combinations are partial, not orthogonal. In particular, flatdemo retrieves four examples from eight by token overlap. They include illustrative addresses and case-specific distinctions. Any difference may reflect example identities or their order. Only the exact same parser contrast isolates that choice from the recovery logic. The reference hint is generated, never treated as a trusted ID. It competes with existing state retrieval.

Full-state generation, extra proposal verification and the largest stacked pipeline were not prioritized. The smaller combinations already showed substantial precision and coverage errors. No inference of superiority over an unmeasured arm is justified.
