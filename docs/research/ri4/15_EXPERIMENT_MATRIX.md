# Registry and experimental order

| Stage | Inputs | Runner | Output and interpretation |
|---|---|---|---|
| 0 | RI3 dev + val | [Oracle substitutions](oracle.py) | [13 interventions](oracle.json) × 2, fixed proposals |
| 1 | Isolated synthetic fixtures and RI4 dev or val | [Components](13_COMPONENT_EXPERIMENTS.md) | Local reducer, retrieval, logic, security, policy |
| 2 | 6 dev projects | [12 screens](engine.py) | [logs](runs/), raw completions, token counts, prompt digest and T4 environment |
| 3 | Same dev stream | [Pointer replay](counterfactual.py) | [Frozen output intervention](results/dev-router.json), separate from free-running R1 |
| 4 | 6 validation projects | [Selection](score.py) | Mandatory B0/B1 and two highest-ranked challengers. No new tuning. |
| 5 | Separate 6-project key | [One-use export](transfer.py) | Mandatory controls and validation winner. Test never used in selector. |
| 6 | Completed saved runs | [Audit](analysis.py) and [replay](invariants.py) | Sensitivity, source checks, context changes and trajectory ablations. |

The first nine dev arms use the engine frozen in 04d6873. Additional development challengers were preregistered at 0afb89b and 9426599 before validation under the extension rule. Initial controls ran on the earlier module. All raw events are decoded again under the final module. A matching replay verifies downstream parsing, not a bitwise regeneration of model text. The paper connections and rejected variants are recorded separately. No external oracle labels, test IDs or production records are in model context.
