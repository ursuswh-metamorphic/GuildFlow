# Attribution by intervention
The [table](13_EXPERIMENT_RESULTS.md) compares complete trajectories. Oracle inputs are diagnostic upper bounds or partial replacements. No oracle enters the main run.

| Failure surface | Observation | Attribution |
|---|---|---|
| Semantic recognition and operation | B6 missed 40/48 validation additions. The English opening Schedule was missed. Other languages also lost the second item. | Surface parser vocabulary and act segmentation, no new neural observation. |
| Atomicity | On dev, B0:one retains just the first event. JGA drops from 1 to 0. | Missing the second creation invalidates later edits. |
| Retrieval | B6:ref replaces only emitted placeholders with aligned labels. Validation JGA remains zero. | Correct references cannot restore omitted operations. This is an alignment intervention, not perfect search. |
| Predicted state, supplied operation | B6:intent uses gold triples with indirect IDs replaced by pointer classes. Validation references 60/72 and JGA .617. | Withdrawal queries map to polarity, losing the distinction between opening and most recent. See [anchor experiment](DST.md). |
| Supplied state, predicted operation | B6:state resets active records each turn, retaining predicted indexes. JGA .375. | Earlier errors amplify current mistakes. Partial reset is not complete recovery. |
| Reducer | B0:events and B6:events take fully resolved gold events, including target. Both agree with the independent state implementation on all prefixes. | No reducer discrepancy on supported events. This does not certify hostile inputs. |
| History and context | Truncated window, dependency and version ablations lose answers. A repeated deadline masks revision drift. | [Memory intervention](07_TOEG_MEMORY_EXPERIMENTS.md) isolates missing evidence from semantics. |
| Verifier | One-sided fault injection rejects even correct proposals with a wrong reading. Joint corruption passes simple agreement. | Agreement cannot identify which side failed. [Stress](18_ADVERSARIAL_EVALUATION.md) |
| Truncation | Old 1024-token batch invalid. The 4096 MINIMAL archive is complete for three D5.3 batches. | Fourth batch failed at dispatch. No model comprehension inference from 429. |

The oracle and predicted arms interact. Their deltas cannot be added. No cross-model conclusion follows.
