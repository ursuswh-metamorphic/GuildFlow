# M2 · Cue transfer fails

[Protocol](07_EVALUATION_PROTOCOL.md), [predictions](ops.json), [scorer](operations.py), [independent counts](independent_m2.py). No training beyond fitting a TF-IDF vocabulary on eligible development projects. Current text only. Exact means equal operation sets, ignoring event order and repeated operations. A correct label need not imply a correct target.

| System | Dev macro F1 | Validation P | R | F1 | Exact /384 |
|---|---:|---:|---:|---:|---:|
| ADD or majority | .0627 | .0428 | .1429 | .0658 | 115 |
| Nearest char n-gram | .6816 | .3364 | .4017 | .3609 | 150 |
| First cue | .7374 | .2387 | .3528 | .2643 | 141 |
| Multiple cues | .7535 | .2572 | .4376 | .3039 | 128 |

Raw prefix metrics include per-class precision, recall, F1 and support in classes order. Weighted by row frequency across templates. An all-zero nearest tie inherits the first eligible row. Macro uses seven fixed classes. The tiny number of language-confounded projects rules out a reliable confidence interval.

[Round two](round2.md) after validation feedback used development only. Boundaries and explicit negative stance masking tied the original .75346 at 288/384. Quote and conflict handling fell to .71053 at 288/384, 379 covered (288/379 correct on covered). All five targeted controls passed. No new validation estimate. Do not deploy or promote. Test independent language/domain crossings and implicit disagreements before investing in an encoder.
