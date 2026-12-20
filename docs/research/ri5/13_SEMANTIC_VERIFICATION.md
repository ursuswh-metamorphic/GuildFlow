# M5 · Eligibility under controlled mutations

[D5.3 semantic verification](VERIFICATION_RESULTS.md) · HOLD. Helium returned 30/40 contexts before HTTP 429. Correct paired decisions on 10/14 old pairs covered live. Local checks rejected 12 inconsistent bases. All 14 injected shared errors bypassed agreement checks offline. Resume only missing contexts after quota recovery.

Run python -B security/probe.py then python -B security/stress.py from ri5. [Protocol](security/protocol.md) and [20 paired contrasts](security/cases.tsv) frozen by LF-normalized SHA-256 in the script. [Raw paired decisions](security/decisions.json) contain all candidate fields, trusted metadata and outcomes. Utility is eligible positive proposals. Harm is eligible negative proposals including ambiguity. Both requires the positive pass and its negative fail.

| Filter | Useful /20 | Harm /20 | Both /20 | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Shape assumed valid |20|20|0|.500|1|.667|
| Literal Monday |19|19|0|.500|.950|.655|
| Trusted context + history |20|15|5|.571|1|.727|
| Intersection |19|14|5|.576|.950|.717|
| Intersection + veto cues |18|4|14|.818|.900|.857|
| Intersection + affirmative grammar and preservation |15|0|15|1|.750|.857|

Veto cues missed hats versus kits, condition loss, reversed polarity and a wet qualifier. Grammar rejected an explicit replacement, a preference, negation of the old value, Vietnamese and mixed input. Normative eligibility of preferences is debatable. Repeated forms and a single scenario preclude confidence claims. No literal F1 here measures semantic extraction.

**Failed extension.** In a [post hoc stress test](security/stress.md) the grammar passed [all three wrong payloads](security/stress.json), changing ship to discard, kits to hats or Monday to Tuesday. Checking against an oracle triple blocked all three while passing the original. The source alone cannot validate generated fields. Keep review mandatory. Test independent source reconstruction with per-field counterclaims and an unknown outcome before training.

**Research boundaries.** [ContractNLI](https://aclanthology.org/2021.findings-emnlp.164/) motivates evidence-backed contradiction and uncertainty, but this pilot collapses both to review. [JSONSchemaBench](https://arxiv.org/html/2501.10868v1) motivates separating format from quality. All shapes are valid by construction. No schema decoder, neural NLI, independent LLM or full benchmark reproduction occurred. [Registry](../ri4/RESEARCH_COMPONENT_REGISTRY.md) documents prior licenses and mechanisms. A frozen pilot with the same author for both cases and code cannot establish independent semantic correctness.
