# Speech act and target verification

Hypothesis before inspection: requiring the speaker's present stance plus a unique target protects better than repeated event prediction. The predicted tradeoff was abstention on pronouns. Actual lost controls involved a possessive and a conjunction.

[Freeze](sv_freeze.json) covers rules, protocol, legacy guard and inputs. [Decisions](sv_results.json) record injected common failures and CPU costs. No neural inference here. Each bad proposal gets an equally wrong matching verifier reading with the full turn as witness except the missing evidence case. Good proposals get correct readings. Every arm includes the RI-5 guard. Act checks speech cues, contradiction, reporting, conditions, partial clauses and schedule direction. Target checks contrasting item words plus a small authored alias lexicon. Joint combines them. Hybrid adds a fixture for a trusted head discrepancy. Selective additionally holds questions/exclamations and explicitly rejects incompatible unique targets.

|Arm|Legacy valid passed /14|Legacy invalid passed /14|Challenge valid passed /9|Challenge invalid passed /23|Challenge holds /32|µs per decision|
|---|---:|---:|---:|---:|---:|---:|
|Agreement|14|14|9|20|0|36.18|
|Act|14|6|9|7|13|29.13|
|Target|13|2|7|16|6|40.27|
|Joint|13|0|8|3|18|50.43|
|Hybrid|13|0|8|2|19|39.36|
|Selective|13|0|8|0|19|38.80|

No valid hard rejection in these matching arms. Count valid holds as unavailable utility. Selective held 10/28 legacy proposals and 19/32 challenge proposals. Joint beat either single cue on legacy harm. Its unique-word rule misses the plural possessive guests and cannot handle true joint support of two items. Act alone cannot separate redirected edits. Target alone accepts historical denial about an explicit item. No reliable CPU ordering follows from one timing sweep of 50 warm iterations.

The challenge examples and rules were developed by the same researcher. Old scripts were visible during lexicon design. This is diagnostic development data. The fixture marked tail directly supplies the fact of a missing latest revision to hybrid/selective, so its one-case gain is **not** empirical evidence of revision discovery. See the separate independent head comparison in [tests](sv_tests.py). No semantic inference uses a trusted latest revision in the joint arm.

Run from this directory with RI-5 Python and jsonschema. Run `python -B -m unittest sv_tests` for reproducible replay without rewriting evidence. Running `python -B sv_eval.py` regenerates decisions and variable timing in place, so use a disposable checkout. All four tests and Ruff lint passed. No external requests.
