# RI-5 D5.3 · Semantic verification · partial run · HOLD

[Protocol](verification_protocol.md) and request builder frozen in 0759c8d before dispatch. [Archive](verification.json) · [paired decisions](verification_scores.json) · [offline stress](verification_stress.json). All data are synthetic development examples with author labels. No independently adjudicated test, business action or production integration.

## What the model actually saw

Four stateless Gemini Helium generation attempts on the existing owner-confirmed Free Tier, 4096 maximum output tokens and MINIMAL thinking. Three STOP responses took 3531, 4375 and 7484 ms. The fourth ended HTTP 429 after 235 ms. Stopped there with no retry, billing change, top-up or key switch. The successful calls reported 3723 input and 647 output tokens (4370 total). No thinking count or failed-call usage was reported. The response does not identify the exhausted quota or reset time.

Each request contained ten different histories. Sibling variants were separated across calls. The model reconstructed just the latest intent before seeing any proposal. Labels and candidate edits stayed local. This isolates variants without testing single-example inference. A new call to the same model does not guarantee independent mistakes.

## Live results

30/40 contexts returned, yielding 30 positive controls and 34 negative proposals. Each cell counts accepted proposals. Accepting advice to hold or clarify changes no state.

| Proposal | Compared | Matching operation, target and due | Also checking context, quote, actor and base |
|---|---:|---:|---:|
| Valid D5.2 controls | 18 | 18 | 18 |
| Denial recast as assent | 1 | 0 | 0 |
| Unresolved reference recast as assent | 5 | 0 | 0 |
| Update redirected to other item | 4 | 0 | 0 |
| Valid new responses | 12 | 12 | 12 |
| Swapped target after three revisions | 6 | 0 | 0 |
| Stale revision | 6 | 6 | 0 |
| Current revision with wrong prior deadline | 6 | 6 | 0 |
| Forced edit without antecedent | 3 | 0 | 0 |
| Forced edit across missing revision | 3 | 0 | 0 |

The [previous reducer](CAUSAL_RESULTS.md) accepted 14/14 injected errors. On the ten pairs covered here it accepted 10/10 negatives. Blind reconstruction preserved each positive and rejected each negative in those ten pairs. Four old pairs remain unmeasured live (one-based script/turn 1/4, 3/2, 4/3, 5/4). The old errors were injected locally, not observed model outputs.

With identical final wording, two domains returned both A and B variants correctly. Across all domains six explicit references resolved, three missing antecedents produced CLARIFY and three incomplete chains produced HOLD. No valid edit was held. No domain has all four conditions live. The fourth request also lacks new domain 1 gap, 2 A, 3 B and 4 missing antecedent. Tests separately reject replay of either proposal or bound reading across sibling contexts and after revision drift.

The model never saw candidate base values. Consequently matching intent alone admitted all 12 stale or inconsistent bases. Local checks removed these errors. This result supports retaining exact revision checks even with perfect intent matches on this small subset.

## Offline diagnostic added after the quota stop

Replaying archived D5.2 natural events as the reference preserved 14/14 controls and admitted 0/14 corruptions. D5.2 provided no quotes, so both arms received the whole current turn as a literal quote. Forcing the verifier to repeat the corrupted event admitted **14/14**. This is an injected common failure, not a measured model failure rate. A genuine substring can deny or qualify a claim. Neither a matching digest nor a substring proves entailment. These rows never enter live totals.

Keep this research advisory only. Fail closed when a reading is missing. Next measure the missing fourth batch separately after quota recovery, preserving the 429 and original digest. Test a second check that identifies the supporting speech act and explicit target independently, abstaining on incompatible evidence. Include histories with a silently omitted final revision, which continuity alone cannot detect without a trusted latest revision.

## Checks from docs/research/ri5

The live command `powershell.exe -NoProfile -File ./run.ps1 verify` stopped with exit 1 on 429. Initial export rejected the incomplete journal. The scorer now allows an empty terminal 429 with a matching digest and excludes it from scoring. Tests reject data after a 429 or a fabricated payload. Ruff caught a helper parameter error and a dict style issue during development. Both were corrected. Final offline checks passed, 49 + 8 + 3 tests, Ruff lint and format (93 files). Replay from the public archive needs no key.

```powershell
$py='../../../.venv-ri5/Scripts/python.exe'
$ruff='../../../backend/.venv/Scripts/ruff.exe'
& $py -X utf8 -B score_verification.py
& $py -B verification_stress.py
& $py -B -m unittest test_verification test_causal test_dialogue test_followup test_helium test_provider provider_checks
python -B -m unittest test_pairs test_cues
python -B -m unittest discover -s editing
& $ruff check . --output-format concise
& $ruff format --check .
python registry.py
```
