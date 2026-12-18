# 05 · Ordered hypotheses

1. The same Qwen model with active IDs and prior turns should improve target selection over current only. Separate ADD content from edits that require an unavailable ID.
2. Selection may suppress chat hallucinations but can misclassify indirect requests. Make its hint reversible. Decomposition may recover coordinated items at the cost of losing qualifiers. Test each before combining.
3. Field checks should reject invented spans. Measure loss of supported paraphrases under fixed proposals, including errors passed to subsequent turns. No provenance claim based only on matching characters.
4. Selective updates should preserve unrelated keys. Compare against reset and generated full snapshots. An invalid proposal preserves prior state, so always report rejection.
5. A proposition and an owner filter should help reference recall. If excluded entities produce wrong implicit matches, compare a dual ranking which abstains on disagreement. Count lost benign matches.
6. JSON validity may conceal hostile edits. Stress duplicate keys, invented entities, wrong polarity, changed speaker and stale keys. A grammar is insufficient evidence of safety.

Stop criteria, measurements and tie rules were fixed in [08](08_EVALUATION_PROTOCOL.md). The final decision ledger records which tests actually ran.
