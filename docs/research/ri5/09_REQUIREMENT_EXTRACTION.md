# E5.1 · Isolating segmentation on CPU

[Protocol](extraction/protocol.md) and [18 synthetic utterances](extraction/cases.txt) were written before execution. All labels and rules came from one researcher with knowledge of the examples. This is a development diagnostic with high template bias. It cannot establish an accuracy gate. Run python -B extraction/probe.py from ri5 with Python 3.12.2, standard library. [Raw predictions, denominators and scores](extraction/results.json).

| Cumulative mechanism | Action/object F1 | Exact six-field F1 | Whole turns /18 | Conditional tuple recall /5 |
|---|---:|---:|---:|---:|
| Single frame | .3590 | .2564 | 5 | 3 |
| Split and label connective | .7619 | .6667 | 8 | 4 |
| Copy missing object from right | .8444 | .7556 | 11 | 4 |
| Abstain on quotation and trailing it | .9268 | .8293 | 15 | 4 |

Single is capped at one frame, making the first difference partly structural. Inheritance recovered three shared objects. The last four gains were empty predictions on negative controls. A legitimate request containing quoted literal text would also be rejected. Cases 6, 11 and 12 retain the same mistakes. A leading condition disappears, a named actor becomes the speaker, and Vietnamese “không chỉ” is mistaken for prohibition. Future comparisons should counterbalance genuine quoted literals with untrusted sources and contrast local versus distributive condition readings under blind annotation. The six fields omit modality, uncertainty, acceptance and revision identity. Source line alone does not prove correct interpretation. Use this as a diagnostic only.

## Upstream verification

[RI2 versions, dependencies, published scores and checkpoint details](../ri2/semantic/README.md). In extraction, stage the three original files under .ri2 as in [RI2 helper](../ri2/semantic/components.py), install its scikit-learn dependency and run python -B recheck.py. [Observed component output](extraction/upstream.json). No source redistribution. The helper checks normalized SHA-256 before loading selected definitions.

* [ReqLens MIT](https://github.com/pld4kor-dot/ReqLens/tree/17630ea3150a86c1183346611564095254d5c346), ReqLens/src/reqlens/agents/{extraction_agent,evidence_agent}.py. Re-ran text dedup and direct span retrieval with a stub index. Normalizing whitespace at edges and case removed Lin. One present key prevented fallback for the missing one. Keep speaker, span completeness and message identity separately. No Azure evaluation.
* [OpenIE6 GPL-3](https://github.com/dair-iitd/openie6/tree/1abe90eb417e60c3a91d591902c84c0a46769710), data.py. Re-ran coordination splitting given oracle coordinates. And and or produced identical pairs, nor and ampersand were pruned. Retain connective metadata outside the projection. No grid training, neural span prediction or CaRB scoring.
* [Claimify](https://aclanthology.org/2025.acl-long.348/) selection is adapted as a negative eligibility control only. The earlier CSV experiment concerns factual claims. No official runner or dataset reuse rights assumed.
* [Dense X](https://github.com/chentong0/factoid-wiki/tree/b066e8b435d9de2def0983179216ae7a480b02f2) motivates self-contained proposition objects. Copying across conjuncts is a concept adaptation. RI2 ran the FLAN checkpoint separately. Apache repository license does not settle weights or corpus rights. No new Propositionizer inference.

The first two are component reproductions. No published end-to-end metric was reproduced. No external inference, GPU or product changes.
