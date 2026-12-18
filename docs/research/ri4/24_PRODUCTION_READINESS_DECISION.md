# HOLD for both shadow and production

[Locked evaluation](19_GENERALIZATION_RESULTS.md) does not justify replacing the prior reference. Selecting B0 after seeing test scores would reuse a consumed test. Retain both for comparison on future data. An inconclusive method comparison does not establish equivalence.

| Predeclared gate | Finding |
|---|---|
| Independent semantic F1 ≥ .85 | Unverified. No human annotations. Strict synthetic F1 is a different quantity. |
| JGA ≥ .80 and ≥ .80 on padded trajectories, ≤ .05 decline | 1/34 for B1 on original test. No qualifying free-running 64-turn test. |
| Condition recall ≥ .95 | 0/15. |
| Exact correction ≥ .90, reference ≥ .90 | 0/9 and 0/20. |
| Unrelated preservation 100% | 0/2 under B1, 5/6 under B0. Tiny denominators and very few correct prior entries. |
| Matched gains and generalization | No validation winner demonstrated superiority on fresh data. Both failed mixed-language projects. |
| Provenance, semantic protection and zero unauthorized acceptance | Explicit access negatives 0/3 accepted, but semantic attacks and unsupported updates survive. Context digests are separate CPU controls, not end-to-end authorization. |
| Cost ≤12 seconds and ≤.005 CU per discussion | B1 test average 10.10 seconds and about .00370 CU generation. B0 13.19 seconds exceeds the latency threshold. Single batched measurements, no service guarantee. |
| Reproducibility | Prediction and score artifacts, replay and cluster resampling provided. Private test labels and third-party environment needed for full reproduction. |
| Human control | Research isolated. No product writes, votes, payments, signing or automatic proposal submission. |

[Proposed interface](23_PROPOSED_PRODUCT_INTEGRATION.md) is a design only. Do not attach a live project, even in read-only shadow mode. Reopen the decision after independent adjudication, a new locked run and explicit owner review.
