# RI-6 · E1 and E2 · HOLD

One owner-requested Free recheck of the identical missing fourth D5.3 digest used Gemini Helium 4096 MINIMAL. Discovery and policy checks passed. The only generation attempt returned [HTTP 429](recheck.json) after 141 ms, 746.401 seconds after the prior refusal. No response usage, reset time or remaining quota known. No more dispatch, payment, credential change or billing action. Both earlier stops and 30/40 results remain intact. No new Gemini prediction enters these measurements.

## What changed

E1 separates reported speech, denial and conditional language from stance, aligns multiple ISO deadlines and targets, resolves prerequisite direction and distinguishes item I from a pronoun. Early failures included item I and an action word inside a title. Old validation was inspected and used to tune E1. Both E1 and E2 reached 384/384 dev and 384/384 old validation turns. Neither is a generalization estimate.

E1 was nominated at b5f0867 before opening the [54-turn set](transfer.py). Only a Ruff spelling change from re.I to re.IGNORECASE followed before the final E1 archive. E1 recognized more passive responses but lost actionable recall. E2 uses predicted item existence, current speaker positions, last edit and immediate focus, plus expanded multilingual cues. Its rules were informed by the 54 turns. E2 was nominated at 8c07edc before opening [45 additional turns](unseen.py). Two separate agents authored these batches, not independent human reviewers. No training or current project data.

| Batch | Arm | Exact turns | All event F1 | Action F1 | Op macro F1 | JGA | Exact ends | Holds or clarify |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| First | B6 |12/54|.230|.160|.152|.019|0/3|38|
| First | E1 frozen |16/54|.294|.122|.168|.019|0/3|37|
| First | E2 tuned |49/54|.915|.943|.924|.907|0/3|8|
| Second | B6 |35/45|.830|.857|.789|.644|1/3|7|
| Second | E1 |44/45|.980|.987|.962|.956|2/3|2|
| Second | E2 frozen |44/45|.990|1|.994|1|3/3|2|

[First archive](e1.json) · [full comparison](e2.json) · [paired stress](e2_stress.json). Action F1 excludes NOOP and CLARIFY from both multisets. All scores use emitted events after checks and reduction. They include propagation errors. JGA compares all fields after each turn. These are fixture triples, not independent semantic requirement annotations.

Second-batch B6 recovered 33 of 40 actions with four extras. E1 recovered 39 without extras. E2 recovered all 40. Its exact turns were 15/15 English, 13/14 Vietnamese and 16/16 mixed. “Tôi chưa duyệt G.” was held instead of emitted as NOOP. State stayed unchanged. B6 changed four passive turns and four unrelated items. E1 and E2 changed none of those. Both also preserved all 12 old adversarial controls while blocking all 12 corresponding negatives.

## Limits and falsification

Five second-batch messages duplicate prior templates after masking dates, single-letter IDs and punctuation. Scoring only the other 40 decisions with the same preceding histories gives 30, 39 and 39 exact turns respectively. The overlap still contributes to memory. No indirect references were identified in the second batch versus 14 in the first (E1 0 correct, tuned E2 11). The second batch is much easier even for B6. Three short conversations per batch cannot provide meaningful population confidence intervals. Do not pool the two sets as independent E2 validation or extrapolate to 128 turns.

After unblinding, six paired deadline challenges contrasted explicit changes with archived, hypothetical or conditional dates. B6 applied 3/6 valid and 1/6 invalid changes. E2 applied 6/6 valid and **6/6 invalid**. Its time cues can mistake an assertion about a date for a directive. The exploratory Directive filter in [e2_stress.py](e2_stress.py) requires a recognized action and holds suspect qualifiers. It applied 4/6 valid and 0/6 invalid, retained 44/45 on batch two but dropped from 49 to 34 exact turns on batch one. This filter was designed with the probes visible.

Keep B6, E1, E2 and Directive as controls. For the next blind run, cross edit vs report with identical dates and varied actor roles, delayed references and revisions. Require attributable evidence for intent separately from field values. No production or shadow promotion.

## Reproduction

From docs/research/ri6, offline only. Tests compare the saved traces byte-independent via parsed JSON. Both transfer file hashes were committed in the [first](26_EXTRACTION_PROTOCOL.md) and [second](27_SECOND_TRANSFER_PROTOCOL.md) protocols. Rebuild JSON only in a disposable checkout.

```powershell
$py='../../../.venv-ri5/Scripts/python.exe'
$ruff='../../../backend/.venv/Scripts/ruff.exe'
python -B -X utf8 e1.py
python -B -X utf8 e2.py
python -B -X utf8 e2_stress.py
& $py -B -m unittest test_extraction test_evidence test_tracker mem_tests sv_tests integration_tests
& $ruff check .
& $ruff format --check .
```

During development Ruff flagged re.I and dictionary construction. The initial post-hoc reporting edit hit Windows cp1252 decoding and the missing filtered field. Reapplied using UTF-8 and regenerated the audit. The original R conditional cancellation remains an expected failure in test_tracker.

Final offline run passed 25 tests with one expected failure. Ruff lint and formatting passed. The live command powershell.exe -NoProfile -File ./live.ps1 recheck exited 1 at the quota stop.
