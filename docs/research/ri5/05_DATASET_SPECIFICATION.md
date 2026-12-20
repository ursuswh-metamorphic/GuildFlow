# Independent synthetic pilot v1

The data researcher authored these provisional English, Vietnamese and mixed scripts before observing RI5 inference. This is an independent fixture relative to RI4, with no independent human labels. No customer or account data. [Manifest](data/freeze.json) pins exact UTF-8 bytes including LF. Preserve line endings. The private label file and generator reside outside Git with the dataset researcher. A public checkout supports dev and validation replay and blind test inference only. No test access until protocol and candidate lock. Do not regenerate test keys by guessing patterns.

## Historical audit

- [RI1](../requirement-intelligence/BENCHMARK_PROTOCOL.md) held domains apart but reused connective structures. Repeated constructions can reward parsers.
- [RI2](../ri2/README.md) reported perfect oracle state replay while missing all 80 clarifications. Report clarifications separately and preserve quoted distractors.
- [RI3](../ri3/07_DATASET_SPECIFICATION.md) offered six projects in each of dev and validation. Label authorship remained provisional.
- [RI4](../ri4/09_DATASET_SPECIFICATION.md) injected idle turns and made the final position predictive. Here new obligations, revisions, partial support, competing references, revocations and adversarial text continue throughout. Prior test labels were not consulted.

## Sampling and leakage

Each split contains three projects of 128 turns, one per language category and 2–5 contributors. Take prefixes at 8, 16, 32, 64 and 128. The five prefixes are correlated observations, not separate projects. Score once per prefix, cluster uncertainty by project. Three projects cannot support reliable population intervals. Measure event and transition accuracy at each length alongside JGA. Longer prefixes contain more obligations. A change in performance cannot be assigned to memory alone.

Nine domain-specific phrase banks and separate project histories use a shared event simulator with split-specific event weights. Each bank belongs to one project, scenario and split. The simulator samples from active targets and uses lower-numbered prerequisites to avoid cycles. Withdrawal does not implicitly cancel a dependent duty. No policy for reinstating withdrawn requests. Repeated object mentions are deliberate. Vocabulary, actor count, language, template and domain are confounded. Grammatical artifacts and explicit numbered references make this a controlled stress test. The same speech acts recur across splits. This is not semantic independence from a common grammar.

Run python -B data/validate.py. Both public and private consistency checks passed at freeze including SHA256, bounds, role eligibility, ancestry, unchanged fields, literal spans and public-to-private input equality for the private run. Unique messages among 384 per split are 351 dev, 339 validation and 344 test. Zero cross-split identical messages. Exclude duplicated histories or normalized word bigram Jaccard at least 0.8 across splits. Highest pair similarities after ignoring numbers and punctuation were .077 dev–validation, .111 dev–test and .143 validation–test. This checks lexical leakage only. No independent semantic deduplication or historical corpus-wide near-duplicate search. Human semantic review remains required.

## Input contract

Feed only speaker and text in chronological order. Never supply challenge, ops, events, project, language, split, total length or future turns. Turn is one-based local indexing for evaluator reconstruction. Public test inputs have project, lang, turn, speaker, text only. [Label semantics](06_ANNOTATION_GUIDELINES.md). Dev has 422 events, including 69 updates. Validation has 410 events, including 36 updates. Multi-event turns have ordered stance pairs. Exact operation set per turn is distinct from per-class event support.
