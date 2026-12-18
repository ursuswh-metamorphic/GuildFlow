# 16 · Frozen test, synthetic generalization

The selection [lock](configs/lock.json) predates transfer. Only the two eligible GPU configurations were run on the 94 test turns. All invalid rows count. [Complete tables](results/test.md), [compact counts](results/test-compact.json), [direct counts](results/test-direct.json), [uncertainty](results/paired.json).

| Metric | Compact | Direct | Compact minus direct | 2.5–97.5% pair bootstrap difference |
|---|---:|---:|---:|---:|
| Exact item F1 | .36735 | .05000 | .31735 | .13118 to .50000 |
| Exact non-NOOP delta F1 | .55474 | .02632 | .52842 | .37333 to .67517 |
| Free-running JGA | .35106 | .07447 | .27659 | .10937 to .51429 |
| Condition recall | .300 | .100 | .200 | not resampled |

Only seven independent scenario clusters, resampled with replacement 2,000 times. Omitting any one pair leaves the F1 difference between .26844 and .38020. These are descriptive within-corpus differences. A common author, repeated prefixes, unequal lengths, prompt changes and the weak direct comparator preclude population inference. Direct accepted only 8/94 turns. Its JGA was below always-empty (.08511). The RI-2 adapter achieved .11111 item F1 and .12766 JGA. Oracle replay was perfect by construction.

## What broke

- Compact matched 9/32 gold items from 17 predictions. Precision .52941, recall .28125, omission 23/32. Eight unmatched predictions include slot or target errors. Calling all eight hallucinations would overstate the evidence. [Forty unique lexical associations](results/links-test-compact.json) cannot verify the underlying claims.
- 71/94 proposals valid, 40 exact events, 19/58 active-turn states right. 2/36 idle turns produced false changes. Exact corrections 0/8, withdrawals 7/8, stances 12/20. Target hits 19/36 including 12/20 across speakers. Negation had just one positive example. Initial three turns had 22/42 exact states, sixth and later 2/24. Different lengths and difficulty confound propagation.
- Compact F1 / JGA was .316 / .260 English, .500 / .545 Vietnamese and .286 / .364 mixed. Mixed condition recall was zero. Two or three scenarios per language cannot rank language ability.
- [Post-lock paired sensitivity](results/pair_audit.json) is exploratory. All seven shared prefixes produced identical accepted histories within each arm. At the changed turn both gold events and states differ in every pair. Compact changed its accepted output on five pairs but got both events correct on only two. Direct changed three and got both correct on none. Always-empty and compact both got both terminal states right on two pairs. Looking only at the end obscures earlier failures.

## Blinding limits

The author knew all provisional labels. An early local whitespace check printed a truncated fragment of an annotation row. Its split could not be certified from that display. It was not used to adjust the method. Inputs sent for inference were stripped of labels and IDs. Treat this test as consumed, with no guarantee of complete evaluator blinding. No independent human labels, semantic equivalence judgments or adjudication were obtained.
