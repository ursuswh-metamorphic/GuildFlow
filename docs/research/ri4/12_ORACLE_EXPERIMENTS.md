# Counterfactual replay before architecture search

Run python -B oracle.py in RI4. [Counts](oracle.json). Same saved Compact trajectories from RI3 dev and validation (33 + 37 turns, 12 dialogues). Intervene after decoding, preserve all turns, no re-prompt. Count exactly correct resulting states.

| Intervention | Dev | Validation |
|---|---:|---:|
| Free |8|5|
| Replace target only on decoded events |8|5|
| Gold extraction and op with predicted target |19|19|
| Gold non-edits and edit targets with predicted edit payload |24|27|
| Gold op and target, predicted items |9|6|
| Gold op only where decoded |9|6|
| Gold items where decoded |14|15|
| Gold conditions when cardinalities match |8|5|
| Insert missing gold target record before reference |8|5|
| Restore live topology, ownership and stances before turn |12|6|
| Correct first state only |12|7|
| Gold prior each turn |17|17|
| Gold complete event, deterministic update |33|37|

Oracle retrieval injects the missing record, including its values. Graph here means active ID and stance projection, no inferred dependency gold. Edit oracle keeps the model payload even if op is wrong. Empty decoded events cannot be repaired by target substitution alone. These are conditional sensitivity tests. The interventions overlap, alter eligibility and cannot partition causal percentages or estimate model behavior under different prompts.
