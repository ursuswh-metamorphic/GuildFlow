# val · frozen prediction readout

All rates are proportions. Missing denominators are shown as dashes. Rows marked A0 and A2 are historical adapters. Empty and oracle are controls. See [metrics](../08_EVALUATION_PROTOCOL.md).

| Method | f1 | delta | jga | condition | negative | target | valid | op | abstain |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0 | 0.04 | 0.03077 | 0.0 | 0.0 | 0.5 | 0.0 | 1.0 | 0.21622 | 0.0 |
| A2 | 0.11111 | 0.05714 | 0.13514 | 0.0 | 0.5 | 0.0 | 1.0 | 0.35135 | 0.0 |
| compact | 0.1 | 0.35294 | 0.13514 | 0.6 | 0.0 | 0.35294 | 0.64865 | 0.43243 | 1.0 |
| direct | 0.13333 | 0.06667 | 0.16216 | 0.2 | 0.0 | 0.0 | 0.05405 | 0.05405 | 0.0 |
| empty | 0.0 | 0.0 | 0.13514 | 0.0 | 0.0 | 0.0 | 1.0 | 0.24324 | 0.0 |
| flatdemo | 0.08333 | 0.25 | 0.13514 | 0.6 | 0.0 | 0.23529 | 0.78378 | 0.43243 | 1.0 |
| gate | 0.0 | 0.22222 | 0.13514 | 0.2 | 0.0 | 0.11765 | 0.48649 | 0.27027 | 1.0 |
| oracle | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |

## Operation and content diagnostics

| Method | Raw op hits | Decode failures | Schema/reference rejects | Lexical rejects | Accepted | Item TP | FP | FN | JGA exact | N |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| compact | 19 | 10 | 3 | 0 | 24 | 1 | 6 | 12 | 5 | 37 |
| direct | 20 | 0 | 32 | 3 | 2 | 1 | 1 | 12 | 6 | 37 |
| flatdemo | 21 | 2 | 3 | 3 | 29 | 1 | 10 | 12 | 5 | 37 |
| gate | 16 | 9 | 10 | 0 | 18 | 0 | 5 | 13 | 5 | 37 |

## Fixed proposal ablations

| Mode | Turn only evidence F1 | Field F1 | Turn only JGA | Field JGA | Reset JGA | Changed JGA | First 3 | 6th and later | Wrong idle change rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| compact | 0.1 | 0.1 | 0.13514 | 0.13514 | 0.16216 | 0.04 | 0.27778 | 0.0 | 0.08333 |
| direct | 0.11111 | 0.13333 | 0.13514 | 0.16216 | 0.16216 | 0.08 | 0.27778 | 0.0 | 0.0 |
| flatdemo | 0.07407 | 0.08333 | 0.13514 | 0.13514 | 0.16216 | 0.04 | 0.27778 | 0.0 | 0.16667 |
| gate | 0.0 | 0.0 | 0.13514 | 0.13514 | 0.13514 | 0.04 | 0.22222 | 0.0 | 0.08333 |

## Language diagnostics

| Method | Language | F1 | Delta | JGA | Condition | Target |
| --- | --- | --- | --- | --- | --- | --- |
| compact | mix | 0.33333 | 0.5 | 0.27273 | 1.0 | 0.75 |
| compact | vi | 0.0 | 0.28571 | 0.06667 | 0.5 | 0.14286 |
| compact | en | 0.0 | 0.28571 | 0.09091 | 0.5 | 0.33333 |
| direct | mix | 0.4 | 0.2 | 0.36364 | 1.0 | 0.0 |
| direct | vi | 0.0 | 0.0 | 0.06667 | 0.0 | 0.0 |
| direct | en | 0.0 | 0.0 | 0.09091 | 0.0 | 0.0 |
| flatdemo | mix | 0.33333 | 0.5 | 0.27273 | 1.0 | 0.75 |
| flatdemo | vi | 0.0 | 0.16 | 0.06667 | 0.5 | 0.0 |
| flatdemo | en | 0.0 | 0.13333 | 0.09091 | 0.5 | 0.16667 |
| gate | mix | 0.0 | 0.33333 | 0.27273 | 0.0 | 0.25 |
| gate | vi | 0.0 | 0.22222 | 0.06667 | 0.0 | 0.0 |
| gate | en | 0.0 | 0.13333 | 0.09091 | 0.5 | 0.16667 |

## Compute

| Method | Requests¹ | Tokens in | Tokens out | Seconds | s/discussion | Peak GiB | Mean score |
| --- | --- | --- | --- | --- | --- | --- | --- |
| compact | 37 | 20913 | 434 | 53.45 | 8.91 | 6.569 | 0.196027 |
| direct | 37 | 16175 | 1640 | 102.81 | 17.14 | 6.433 | 0.12072 |
| flatdemo | 37 | 21431 | 450 | 57.21 | 9.54 | 6.58 | 0.156157 |
| gate | 65 | 36306 | 439 | 72.2 | 12.03 | 6.517 | 0.11912 |

¹ One example per stage, GPU tensor batches shared. Generation time excludes setup. Selection mean is (exact item F1 + exact delta F1 + JGA)/3. Speed versus mean score frontier on this split: compact.
