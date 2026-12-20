# Failure paths

| Observation | Discriminating next test |
|---|---|
| 60/85 distinct edit prompts start with ADD, no output hits 240 | Pair bracket/no bracket and schema guidance under matched input, randomize mapping order. |
| 68 nested named responses | Measure raw first token separately from parser normalization, with equal examples. |
| Shared domains and templates | Independent paraphrases, cross each intent with at least two language/domain combinations. |
| 116 extra withdrawals from a noun | Include substring traps and withheld multilingual negatives. Do not repair scores on the consumed validation data. |
| No repair in 12 dirty patch cases | Separate source lookup from permission. Show original revision and request explicit review on disagreement. |
| Composite description accepted | Retrieve evidence at one revision before comparing. Maintain ambiguity and consent separately. |
| Unsupported actor substitution accepted | Require unchanged identity at the trusted boundary and preserve dissent. Block all autonomous edits. |

[Critic](21_MULTI_AGENT_DEBATE_LOG.md) recomputed all 50 M2 prefix records. Neither agent review nor exact string agreement establishes independent human semantic correctness.

## Post-pilot distinction

The [4096 experiment](HELIUM_4096.md) separates transport completion from literal answer matching. An edit can preserve the temporal relation in “by dusk” while the key requested “dusk”. Define whether the slot contains only a value or includes its preposition before future labeling. Do not normalize away “before”, “by” or “after” in general. Losing the relation can change an obligation. Keep this key frozen.
