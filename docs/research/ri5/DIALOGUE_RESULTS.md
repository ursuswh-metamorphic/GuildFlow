# D5.1 · Multilingual state replay with Gemini Helium

**Research only.** [Original protocol](dialogue_protocol.md) at 63990dd, [supplemental endpoint](dialogue_extension.md) at d3244f8. [Screened calls](dialogue.json), [turn scores](dialogue_scores.json), [scorer](score_dialogue.py), [fixture policy](06_ANNOTATION_GUIDELINES.md). Python 3.12.2, google-genai 3.12.0, returned model gemini-helium, 4096 output, MINIMAL, JSON schema. No second credential, payment, billing change, Colab, production or validation/test data.

## What the system did

Each call contained separate live maps for three projects, each followed by eight new messages. Each subsequent map was computed solely from the earlier predicted events. The provider never saw expected events, challenge flags, future blocks or test labels. The application of updates, owner assignment, revision increments, active stance reset and carry-forward were deterministic. The trace keeps older decisions reconstructible. The model proposed operations, target identifiers, literal fields for additions, and changed timing and prerequisites for edits. This tests a model with a reducer, not autonomous generation of entire snapshots.

| Stream | Exact ordered events | Update and resulting target | Ordered references | Partial stance pairs | Unrelated records retained | Exact block ends |
|---|---:|---:|---:|---:|---:|---:|
| English | 32/32 | 4/4 | 17/17 | 4/4 | 15/15 | 4/4 |
| Vietnamese | 32/32 | 9/9 | 18/18 | 4/4 | 38/38 | 4/4 |
| Mixed | 32/32 | 4/4 | 13/13 | 2/2 | 26/26 | 4/4 |
| Total | 96/96 | 17/17 | 48/48 | 10/10 | 79/79 | 12/12 |

Each endpoint at 8, 16, 24 and 32 was 3/3. The registered primary run covered 72 turns with 9/9 endpoints and 13/13 edits. D5.1b added 24 turns with 3/3 endpoints and 4/4 edits. Retrospective turn JGA was 96/96. No incorrect prior occurred, so recovery is unmeasured. All 17 edit conditions and dependency slots matched. All six quoted or foreign actions produced NOOP. No guard rejection was needed on live outputs. Supports for ADD, UPDATE, REVOKE, CONFIRM, REJECT, CLARIFY and NOOP were 37, 17, 7, 20, 14, 5 and 6 respectively. All operation precision, recall and F1 values were 1.0 on these 106 events only.

Three hand-authored, templated dev projects share a simulator. Replacing every digit sequence with a constant leaves just 34 distinct utterances. Languages and domains are confounded. A batch exposes later messages inside each eight-turn window and other streams. Only block ends avoid later-turn visibility within each history. Nested observations are correlated. No inference about population accuracy, low-resource language quality, independent human correctness or 64–128 turn stability follows. The earlier single-message classifier did not have the same context or schema.

## Dispatch ledger

| Block | Reported input | Visible | Total | Wall ms |
|---|---:|---:|---:|---:|
| 1–8 | 1011 | 372 | 1383 | 5266 |
| 9–16 transient | unknown | unknown | unknown | 5469 |
| 9–16 retry | 1525 | 309 | 1834 | 2844 |
| 17–24 | 1756 | 584 | 2340 | 3578 |
| 25–32 supplemental | 2003 | 449 | 2452 | 3032 |

Four STOP responses account for 8009 reported tokens. Reasoning was unreported. The unsuccessful attempt has no usage metadata. Total dispatch duration was 20.189 seconds including that failure, excluding pacing and discovery. Attempt starts were at least 65 seconds apart. The first journal reached its four-dispatch ceiling and exited with RuntimeError before block four. The registered extension used a separate one-attempt journal for the unseen final block only, reconstructing and verifying all prior prompt digests. No quota retries or model changes. Free Tier was owner-confirmed. Response metadata cannot attest to a billing statement or available quota.

## Falsification

[Offline mutations](dialogue_stress.json) replace an explicit prerequisite with nothing on 15 gold edits and propose a confirmation for three quoted instructions. Under correct priors the reducer accepted all 18 corruptions, 17 changing state. These are injected errors, not observed model predictions. An [exploratory screen](dialogue_guard.py) checks complete object boundaries outside quotes and exact prerequisite mentions. It blocked 18/18 and retained all 96 controls on these same templates. It still accepted a confirmation for “I never confirmed panel 1” and rejected genuine support for a quoted object. Do not promote either guard. Signed agreements and consent remain outside this experiment.

Next use fresh human-authored conversations, delayed ambiguous anaphora, historical objections and adversarial negations. Compare one-turn causal inference to eight-turn blocks before attributing any gain to model ability. Require independent adjudication and keep HOLD.

## Reproduction

Run offline from this folder with the RI5 dependencies.

~~~text
python -X utf8 -B score_dialogue.py
python -X utf8 -B stress_dialogue.py
python -X utf8 -B dialogue_guard.py
python -X utf8 -B -m unittest test_dialogue test_followup test_helium test_provider provider_checks
python -B -m unittest test_pairs test_cues
python -B -m unittest discover -s editing
ruff check .
ruff format --check .
python registry.py
~~~

The offline scorer rebuilds the next prompt and checks the recorded digest, response schema, order, spacing and model. It skips a recorded transient without advancing turn indexes. The original scorer halted on that row, and an intermediate export correctly refused a pending dispatch. The final scorer retains the failure and handles the registered fifth entry. No live rerun is needed. Operator invocations were powershell.exe -NoProfile -File ./run.ps1 dialogue and then the endpoint action. Both journals are spent.
