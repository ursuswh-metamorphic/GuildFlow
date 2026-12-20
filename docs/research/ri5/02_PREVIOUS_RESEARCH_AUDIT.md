# RI5 evidence audit · Agent H

## Why retain the historical failures?

| Source | What the evidence allows | Control retained |
|---|---|---|
| [AI architecture](../../ai/ARCHITECTURE.md) | Advisory model outputs and the execution boundary have separate controls. | Do not treat metadata or actor selection as an authorization event. |
| [RI1](../requirement-intelligence/FINAL_REPORT.md) | AD6 validation literal F1 .980 failed to generalize on the structural challenge. Local scope macro F1 peaked at .514. | Distinguish literal coverage, scope, semantic fidelity and malformed outputs. |
| [RI2](../ri2/DECISION.md) | A2-B5 field proxy F1 .152, JGA .019, condition recall .188. Conversion disadvantaged A0. | Preserve conditions separately, require comparable output conversion. |
| [RI3](../ri3/19_FINAL_METHOD.md) | Compact won the weighted validation ranking via delta F1 .35294, direct led on item F1 and JGA. | Freeze the selection rule and retain both outcomes. |
| [RI4](../ri4/19_GENERALIZATION_RESULTS.md) | Validation winner B1 lost to B0 on the consumed six-project test. | Use new projects. No post-hoc reselection on RI4. |

These historical tasks and denominators differ. Do not graph scores as a single learning curve. RI1 through RI3 are source checks here, with RI3 Compact traces additionally exercised by RI4 replay.

## Independent public replay

Detached worktree at 739716daffe835dcd3368dc7c6cfd2a7276ad87b, Python 3.12.2, no RI4 test key present. All 12 commands below exited zero with 6 + 1 + 4 tests passing. Git status stayed clean. Run only in a disposable worktree as the scripts rewrite reports.

~~~sh
cd docs/research/ri4
python -X utf8 -B data/validate.py --public
python -X utf8 -B data/policy_audit.py
python -X utf8 -B oracle.py
python -X utf8 -B independent/check.py
python -X utf8 -B test_release.py
python -X utf8 -B invariants.py
python -X utf8 -B -m unittest discover -s edit
python -X utf8 -B score.py dev
python -X utf8 -B score.py val
python -X utf8 -B counterfactual.py
python -X utf8 -B analysis.py
python -X utf8 -B audit_delay.py
~~~

Summing developer and validation exact states in [oracle.json](../ri4/oracle.json) gave 13/70 free, 13 target-only, 15 operation-only, 29 item replacement, 34 previous-state substitution and 70 complete events. The last number verifies the reducer under supplied correct inputs. These substitutions are overlapping sensitivities on saved predictions, with zero new model generations.

A separate prefix count over every actual calls array in [delay](../ri4/runs/delay.json) yielded 94 starting with the ADD code and two with a nested object, excluding reused batches. Only 3/6 required IDs existed in the supplied prefix. [Metadata](../ri4/results/delay.json) confirms Qwen3-8B NF4, thinking off, 3072 context, output cap 240. The recorded predictions cannot identify the effect of precision, thinking or model family.

Checked [public locked counts](../ri4/results/test.json) by recomputing F1 as twice matches divided by predictions plus gold. B1 had 4/24 = .16667, JGA 1/34 and corrections 0/9. B0 had 6/27 = .22222, JGA 4/34 and corrections 0/9. This verifies aggregate arithmetic only. No private test labels or rescoring were used. An exploratory attempt to treat the public aggregate list as a dictionary raised AttributeError, corrected by iterating the list.

## RI5 registry

Stage all intended RI5 artifacts, then run python registry.py --write inside this directory, stage registry.json and run python registry.py to verify. Hashes cover current worktree bytes for indexed paths, converting CRLF to LF. The registry excludes itself, hidden files, caches and private directories. Untracked research files must be staged before generation. This checksum provides drift detection only. Review the index for sensitive material independently.
