# Ablation on the development split

Six discussions, 34 turns. The primary screen compares complete trajectories, so future inputs can differ after the first changed prediction. [Table](results/comparison.md), [fixed event replays](results/replay-dev.json), [selector sensitivity](results/registry.json). No intervention was selected by the test.

| Contrast | Measured result | Interpretation |
|---|---|---|
| B0 → B2 | F1 .250 → .133, corrections 0 → 0 | Sparse generation alone fails. All eight UPDATE turns got leading code 2 before structural rejection in both arms. |
| H1 → H2 | F1 .258 → .133 | Same direction after graph ranking. Copy is useful only given a correct target and operation. |
| B2 → B3 → H2 | Delta .333 → .292 → .286 | Full prefix dominates both truncated selectors on this metric. H2 links alter three contexts vs lexical on its own prefix. |
| Remove latest revision | 0/34 context differences for H1, H2 and H3 | No discriminating temporal examples under this ranker. An equivalent flat projection suffices. |
| Remove dependencies | Clean traversal 4/4 → 0/4 | Query definition requires dependencies. No such gold edges exist in the language benchmark. Do not attribute an extraction gain to them. |
| H2 → H3 | F1 .133 → .250 and JGA .088 → .176 | An explicit atom inventory may help under sparse graph prompts. Not superior to B1. |
| H2 → H4 and H3 → H5 | No veto, identical primary scores | No empirical protective benefit on natural dev messages. Counterexamples remain. |
| B1 → R1 | Correct edits 0 → 2 of 10, JGA 8 → 10 of 34 | Same four demos. Adds local owner/action patch precedence and changes subsequent context. |
| R1 → no lexical checks | JGA .294 → .294 | No benefit from disabling. Keep checks on safety grounds. |
| R1 → reset | JGA .294 → .176 | Fixed-event state carry helps. This does not remove prompt history. |
| R1 → extra guard | JGA .294 → .265 | Closing known exploits can also reject legitimate changes. Review required. |
| Inherit AND under policy | R1 corrections .20 → .30, F1 .333 → .389 | Annotation sensitivity only. Primary scores remain frozen. |

### Operation naming failure

C0 and C2 got no accepted turns. A [single outer array removal](unwrap.py) on saved dev output affected 33 and 32 rows respectively. It recovered 13 and 14 valid events, .323 and .364 item F1, .118 and .147 JGA, and one and zero corrections. [Machine record](results/dev-unwrap.json). The model saw its own original empty state. Reinterpreting its answers later is a decoder diagnostic, not a new end-to-end result. Do not silently expand grammar after seeing outcomes.

[Router replay](results/dev-router.json) tests invalid-only and unconditional pointer precedence. B1 with invalid-only recovery reaches 1/10 corrections, unconditional reaches 2/10. R1 actually reruns generation on the modified state. Different trajectories can produce equal aggregate scores. No neural full-state generation ablation was run. The [complete snapshot control](08_SEMANTIC_EDITING_METHOD.md) uses deterministic proposals.
