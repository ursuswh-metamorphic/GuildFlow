# E3 · Distinguishing schedule edits from mentions · HOLD

[Protocol](29_LONG_PROTOCOL.md) and classifier frozen at fe36045 before opening transcripts. [Raw causal predictions](long.json) frozen at 618d464 before alias exploration. [Tables by language and intervention](31_LONG_TABLES.md) · [exploratory results](alias_scores.json).

## Provider stop

One new attempt to recover only D5.3 batch four with Gemini Helium Free, 4096 MINIMAL. Current policy and model discovery passed. The same request digest returned [HTTP 429 in 125 ms](quota_intent.json) about 419 seconds after the previous refusal. The service supplied no token count, remaining allowance or reset time. Stopped all live work. No billing change, key rotation, payment or GPU. D5.3 remains 30/40. All new predictions below are deterministic CPU results.

## Evidence boundaries

Three synthetic projects, 128 turns each. The [marsh](horizon_en.py) and [seed library](horizon_vi.py) were authored separately by agents and frozen by digest. Their 256 turns are the primary independent-author comparison, without human adjudication. The [rescue drill](horizon_mix.py) author stopped after 64 turns when network permission was revoked. The lead completed turns 65–128 and added the decoder after model freeze. Its 128 turns are supplemental. The mixed hash in the protocol identifies only the unfinished input. No claims of a fresh human test or independent 384 observations. One project per language confounds language with plot and style. No credible population intervals from three dependent sequences.

Each tracker sees a speaker and the current text, with no future messages or author tags. Active event F1 matches exact triples after reduction, excluding passive acts. UPDATE success requires the entire event list for that turn. Indirect target accuracy requires exact ordered target IDs for non-passive tagged turns. The 90 negative controls are the union of passive turns tagged description, conditional or hypothetical. Some conditions and assumptions overlap. Of these 90 only 56 contain literal ISO dates. All missed updates, abstentions and incorrect actions remain in the denominator. All gold transitions replayed successfully against two implementations. This is structural validation, not semantic annotation review.

## Results

On the two independently authored projects, E2 changed 1/65 passive controls and recovered 9/27 edit turns. E3 changed 0/65 and recovered 11/27, including 2/12 indirect edits. On mixed language E3 recovered 5/11 with no change on 25 controls. E3 inspects modality, historical and reporting cues, explicit scheduling verbs, item identity, previous dates and revision-qualified pointers. Removing typed pointers costs one exact edit overall.

Across the three projects E2 changed four controls (two descriptions and two hypotheticals). E3 emitted zero action proposals on all 90, including 18 holds or clarification responses. E3 recovered 16/38 real edits, missing 22. It resolved only 14/94 indirect target lists. Its overall action F1 dropped from .637 to .587. Restoring correct prior rows each turn raises E3 JGA from .049 to .672 but edits only from 16 to 17. Restoring rows does not repair lost references, semantic mistakes or predicted indexes. The previous six development contrasts kept four valid changes and blocked all six negatives.

## Exploratory refinement

The original classifier treated a historical aside as a veto on a new instruction. Clause isolates local date wording. Alias keeps lexical content from accepted item creations, with no gold dictionary. Clause improved to 21/38, Alias to 25/38. Both allowed a false change on a serial number with an explicit no-change disclaimer. Alias also used the wrong item for an English pronoun at turn 127. Guarded adds an explicit no-change veto and requires a unique substantive match for implicit updates. It recovered 24/38, including 6/15 indirect edits. It changed no tagged negative controls. The 24 include 17/27 on English and Vietnamese and 7/11 on mixed. These changes were designed after reading failures. They need fresh evaluation.

Guarded still changed eight unrelated predicted rows in 2,204 opportunities. Its JGA was .052, with 0/3 correct endpoints. Passive safety is narrower than state safety. Keep HOLD for production and shadow. Next prioritize multi-turn alias provenance, resolving conflicting antecedents and recovery after missed creations. Test against fresh actor-attributed dialogues and independently annotated spans before any promotion.

## Replay

Run in docs/research/ri6. No API key needed. The first two commands regenerate only the new output archives. Use a disposable checkout for regeneration.

```powershell
python -B -X utf8 long_eval.py
python -B -X utf8 aliases.py
python -B long_table.py
$py='../../../.venv-ri5/Scripts/python.exe'
& $py -B -m unittest test_long test_extraction test_evidence test_tracker mem_tests sv_tests integration_tests
& ../../../backend/.venv/Scripts/ruff.exe check .
& ../../../backend/.venv/Scripts/ruff.exe format --check .
```

The live command powershell.exe -NoProfile -File ./live.ps1 intent stopped with exit 1. An earlier local write failed during automatic workspace review. The file was absent on inspection, so the implementation was written again before opening data. Ruff fixed import and style findings. No unfinished agent output was counted as a complete run.

Final replay completed 33 tests with 32 passes and one expected failure inherited from R on conditional cancellation. Ruff lint and formatting passed (73 files).
