# test · frozen prediction readout

All rates are proportions. Missing denominators are shown as dashes. Rows marked A0 and A2 are historical adapters. Empty and oracle are controls. See [metrics](../08_EVALUATION_PROTOCOL.md).

| Method | f1 | delta | jga | condition | negative | target | valid | op | abstain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 1.0 | 0.23404 | 0.0 |
| A2 | 0.11111 | 0.05 | 0.12766 | 0.0 | 1.0 | 0.0 | 1.0 | 0.31915 | 0.0 |
| compact | 0.36735 | 0.55474 | 0.35106 | 0.3 | 1.0 | 0.52778 | 0.75532 | 0.54255 | 1.0 |
| direct | 0.05 | 0.02632 | 0.07447 | 0.1 | 0.0 | 0.0 | 0.08511 | 0.06383 | 0.0 |
| empty | 0.0 | 0.0 | 0.08511 | 0.0 | 0.0 | 0.0 | 1.0 | 0.2766 | 0.0 |
| oracle | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |

## Operation and content diagnostics

| Method | Raw op hits | Decode failures | Schema/reference rejects | Lexical rejects | Accepted | Item TP | FP | FN | JGA exact | N |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| compact | 55 | 16 | 3 | 4 | 71 | 9 | 8 | 23 | 33 | 94 |
| direct | 54 | 0 | 68 | 18 | 8 | 1 | 7 | 31 | 7 | 94 |

## Fixed proposal ablations

| Mode | Turn only evidence F1 | Field F1 | Turn only JGA | Field JGA | Reset JGA | Changed JGA | First 3 | 6th and later | Wrong idle change rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| compact | 0.33962 | 0.36735 | 0.32979 | 0.35106 | 0.18085 | 0.32759 | 0.52381 | 0.08333 | 0.05556 |
| direct | 0.03448 | 0.05 | 0.07447 | 0.07447 | 0.07447 | 0.03448 | 0.14286 | 0.04167 | 0.05556 |

## Language diagnostics

| Method | Language | F1 | Delta | JGA | Condition | Target |
| --- | --- | --- | --- | --- | --- | --- |
| compact | mix | 0.28571 | 0.41379 | 0.36364 | 0.0 | 0.25 |
| compact | vi | 0.5 | 0.62857 | 0.54545 | 0.5 | 0.5 |
| compact | en | 0.31579 | 0.57534 | 0.26 | 0.25 | 0.63636 |
| direct | mix | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| direct | vi | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| direct | en | 0.10526 | 0.04878 | 0.14 | 0.25 | 0.0 |

## Compute

| Method | Requests¹ | Tokens in | Tokens out | Seconds | s/discussion | Peak GiB | Mean score |
| --- | --- | --- | --- | --- | --- | --- | --- |
| compact | 94 | 53878 | 1034 | 128.74 | 9.2 | 6.703 | 0.424383 |
| direct | 94 | 43532 | 4280 | 253.96 | 18.14 | 6.578 | 0.050263 |

¹ One example per stage, GPU tensor batches shared. Generation time excludes setup. Selection mean is (exact item F1 + exact delta F1 + JGA)/3. Speed versus mean score frontier on this split: compact.
