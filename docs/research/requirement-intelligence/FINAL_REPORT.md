# Requirement Intelligence · RI-1 findings

**Keep existing human review.** Signed context helped reconstruct shared actions on short requests, but neither a second pass by the same model nor a duplicate parser reliably revealed missing work. The best observed local scope macro-F1 on the new validation set was .514. That remains below .80. The structural challenge also invalidated a broad claim for the highest surface F1.

## Measurements

Validation contains 20 cases, 24 expected actions, 23 relevant spans across 21 evidence-bearing actions and three empty sets. Live SHOP is a different diagnostic with four development cases and five expected actions. Time is local aggregate compute or measured provider wait in milliseconds, excluding deliberate pacing. Offline atomic F1 and coverage are normalized literal F1 and recall, **semantic F1 UNMEASURED**. Evidence recall in ER rows is eligible-span recall on annotated queries. It is not inferred from downstream labels. Joint requires a matching action, class and clause set. A live decision also requires request support and no review flag. Local verdicts assume source binding, with no independent human entailment. Dashes below are UNMEASURED.

| Configuration | Atomic F1 | Coverage recall | Evidence recall | Scope macro-F1 | Joint correctness | Requests | Tokens | Latency ms | Decision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| AD0 validation | .591 | .542 | — | — | — | 0 | 0 | .02 | baseline |
| AD1 validation | .706 | .750 | — | — | — | 0 | 0 | .13 | loses qualifiers |
| AD4 L5 validation | .739 | .708 | — | — | — | 0 | 0 | .30 | partial |
| AD5 validation | .917 | .917 | — | — | — | 0 | 0 | .43 | research |
| AD6 validation | .980 | 1.000 | — | — | — | 0 | 0 | .60 | challenge failure |
| ER0 validation | — | — | 1.000 | — | — | 0 | 0 | — | full reference |
| ER1 validation @3 | — | — | .957 | — | — | 0 | 0 | — | diagnostic |
| ER3 NDA dev @8 | — | — | .504 | — | — | 0 | 0 | — | limited |
| AD6 + overlap validation | .980 | 1.000 | — | .155 | 9/24 | 0 | 0 | 1.73 | reject |
| AD6 + polarity validation | .980 | 1.000 | — | .514 | 15/24 | 0 | 0 | 1.26 | unsafe on challenge |
| AD6 + selective validation | .980 | 1.000 | — | .451 | 12/24 | 0 | 0 | 1.30 | 13 holds |
| RL2 product SHOP01 | — | — | — | — | — | 2 | 2,924 | 3,046 | collective only |
| RL0 / SV0 SHOP direct | .444 | .400 | — | .533 | 0/5 | 1 | 1,960 | 3,188 | all review |
| AD3 + SV2 SHOP full | .444 | .400 | — | .200 | 0/5 | 2 | 2,480 | 3,311 | repeated error |
| AD3 + SV3 SHOP sparse | .444 | .400 | — | .333 | 0/5 | 2 | 2,323 | 4,749 | no joint gain |
| AD3 + SV4 evidence first | .444 | .400 | — | .200 | 0/5 | 3 | 3,523 | 7,609 | no joint gain |
| AD3 + SV5 fresh audit | .444 | .400 | — | .200 | 0/5 | 2 | 2,485 | 3,390 | no correction |
| Full native RL1, ER4 | NOT_RUN | — | — | — | — | 0 | 0 | — | missing matched models |

Path costs overlap. The journal total is ten calls. See [costs](QUALITY_COST_ANALYSIS.md), [case-level traces](runs/) and [offline commands](EXPERIMENT_REGISTRY.md).

## Answers to the sprint questions

1. **Reproduction.** Executed the original extraction deduper, evidence link selection, dependency pair selector, evaluation chunker and ContractNLI window aggregator with controlled inputs. Reproduced dataset counts and earlier retrieval. Native model runs remain incomplete.
2. **Omissions.** GuildFlow combines early classification with extraction, limits grounding to cited sources and retains one collective scope. It lacks a separate completeness inventory and the full ambiguity, consistency and elicitation sequence.
3. **Attribution.** Known omission and merge mutations pass forward binding. Reverse accounting detected them when given a better inventory. The collective schema itself cannot express two opposing labels. These results cannot attribute errors to an omitted learned agent.
4. **L5.** It improved over whole discussion on new examples but did not preserve its earlier perfect score. It matched 17/24 on validation and only 2/22 on discourse without signed anchors.
5. **Decomposition.** AD6 led literal recovery on both domain splits. Its .237 discourse F1 and three correct discussions out of twelve preclude generalization.
6. **Coverage.** Bidirectional checking led on seeded corruption. A duplicated inventory missed all nine naturally occurring parser errors in the discourse stress panel. Independent structural alarms sacrificed all three benign cases.
7. **Retrieval.** Keep the whole short agreement. All ranked methods tied on synthetic complete recovery. On ContractNLI BM25 had highest span recall at eight and tied for complete recovery, just 271/614.
8. **Scope.** Local polarity had the best validation macro-F1, .514. Direct led among the four-case live arms on raw labels. No live path earned a strict joint success. Do not compare the panels as one leaderboard.
9. **Independent gains.** Signed cues added two exact validation matches. Polarity distinguished explicit bans. Reverse checks added omission detection. No evidence that a repeated same-backbone audit improved labels.
10. **Excess complexity.** Fusion, reranking, a second inventory prompt and universal reassessment lacked a reliable gain. Dense embeddings and native model replication were not tested.
11. **Additional information.** The signed-input ablation isolates access to extra clauses within one grammar. A two-call full and two-call audit comparison produced identical labels. Other live differences remain confounded.
12. **Cost.** Full short context and local checks are inexpensive research controls. Further live sampling of the same design has low demonstrated value. Keep the current product hold.
13. **Research need.** Resolve corrections, shared predicates, exception scope and contraindicating evidence with independent reviewers. Separate long dialogue from vocabulary shift. No broader paper search yet.
14. **Ready.** Existing protections and reproducible offline replay. No new reasoning feature is justified for integration.
15. **Experimental.** All new generators, signed ranking, scope heuristics and adapted specialist stages. See [selection](METHOD_SELECTION.md).
16. **TOEG.** Require stable source intervals, actor and target confidence, active or protected version, restrictions, unresolved coverage and explicit provenance. A proposed action is not an accepted seed.
17. **Next gate.** Two independent annotations, adjudicated semantic matching, new unseen material and a matched-budget retest addressing the two common live errors. Retain these cases as visible regressions. No additional paid spend, model request or application deployment is implied.
