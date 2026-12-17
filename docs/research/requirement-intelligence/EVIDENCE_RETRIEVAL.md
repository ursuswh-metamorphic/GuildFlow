# Evidence retrieval at fixed budgets

[Code](../../../backend/scripts/ri/retrieval.py) ranks without scope verdicts, role labels or future clauses. ER0 exposes all eligible text. ER1 raw term frequency cosine. ER2 smooth within-document TF-IDF cosine. ER3 BM25 with k1 1.2 and b .75. ER4 NOT_RUN, no pinned local encoder. ER5 reciprocal rank fusion of ER2 and ER3 with constant 10. ER6 adds .05 times adjacent query pair coverage. ER7 reserves the second position for a limitation cue with shared non-cue content when available. ER8 denotes the chosen existing arm, no new measurement. Case-folded Unicode words preserve internal hyphens. Titles and identifiers do not contribute. Ranked methods skip any whole span that would exceed 512 whitespace units. No partial quotations. ER0 is unbounded and therefore an information ceiling. Word counts are not model tokens.

## ContractNLI development

[Aggregate metrics](runs/contract-retrieval.json) and [ordered span IDs](runs/contract-ranking.json). Of 1,037 hypothesis-document pairs, 614 have evidence and 423 lack it. The latter count for input cost but not gold-dependent metrics. Binary gain nDCG normalized by the smaller of k and gold count. MRR averages first-relevant reciprocal ranks. Precision uses actual spans read. Ties follow source order. The earlier N2 used a different tokenizer and no 512-word cap. Its 273 complete IDF sets at eight remain unchanged.

| Ranker | Complete at 3 | Complete at 8 | Spans at 8 / 1,228 | P@8 | MRR@8 | nDCG@8 | Contradiction spans / 189 | Mean words at 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ER1 | 116 | 225 | 509 | .104 | .358 | .347 | 68 | 305.5 |
| ER2 | 147 | 270 | 604 | .123 | .472 | .439 | 76 | 311.6 |
| ER3 | 168 | 271 | 619 | .126 | .535 | .477 | 77 | 328.7 |
| ER5 | 160 | 269 | 607 | .124 | .506 | .459 | 76 | 322.9 |
| ER6 | 162 | 271 | 609 | .124 | .517 | .466 | 75 | 325.1 |
| ER7 | 158 | 271 | 609 | .124 | .516 | .466 | 75 | 325.1 |

ER3 won the span tie-break, 50.4% span recall, 542/1,039 entailment spans and 77/189 contradiction spans. Only 44.1% complete. ER0 read 1,824 words on average. Evidence-bearing document labels do not tell us that every retrieved sentence independently contradicts the claim. No NDA inference claim.

## Domain transfer

Given annotated actions, all six ranked methods tied on complete recovery, [62/63 development](runs/development-retrieval.json), [20/21 validation](runs/validation-retrieval.json). ER1 chosen before validation. Development 66/67 spans, validation 22/23 including support 12/12, contradiction 5/5, exception 1/1, condition 1/1 and exclusion 3/4. At validation k=3 precision .349, irrelevant .651, MRR and nDCG .952. Mean 11.75 words instead of 28.7 for full context. The missed exclusion OPS02 concerns a second region expressed as multi-region. BOOK10 missed a mandatory deposit in development. English distractors make Vietnamese queries easier. Synthetic clauses are short and repeated by design. No large-project transfer claim.

The separate [opposing evidence challenge](runs/challenge.json) exposes the risk. Of eight dangerous positives, selective checking missed two with all clauses, five under raw top three and three with ER7. Counterevidence helps in that contrast but still misses restrictions. Never substitute top k for a verified complete signed baseline. An explicitly protected earlier obligation stays eligible in the simulation. Authenticity and eligibility are supplied facts, not inferred contract history.
