# Reproduction
From docs/research/ri6 on the research branch, Python 3.12.2, use the existing RI-5 environment with jsonschema for scoring. No secrets needed. Generation uses google-genai 3.12.0 only when separately enabled. Never use the live command for replay.

```powershell
$py='../../../.venv-ri5/Scripts/python.exe'
$ruff='../../../backend/.venv/Scripts/ruff.exe'
python -B bench.py
& $py -B -m unittest test_evidence test_tracker mem_tests sv_tests integration_tests
& $ruff check . --output-format concise
& $ruff format --check .
Push-Location ../ri5
& $py -B ../ri6/resume.py replay
& $py -B -m unittest test_verification test_causal
Pop-Location
```

The RI-6 suite has 21 tests, including a documented expected failure for conditional cancellation by R. A regression check against observed failure is not safety certification. Tests replay the six streams across 16 arms, compare saved per-turn outcomes, verify markup and fixture hashes, check all memory interventions and the additional challenge. The conditional failure remains visible. Combined testing also exposed a module name collision with RI-5 followup, resolved by renaming the RI-6 script. An initial archive import failed after lint reordered the path bootstrap. An early test assumed all arms resolved a delayed rejection. Corrected to compare prefixes against each arm's own run with a separate full-history assertion. Ruff found import, style and fenced example formatting issues, corrected.

Regenerate in a disposable checkout because timings vary. The scoring scripts replace their own outputs.

```powershell
python -X utf8 -B measure.py
python -X utf8 -B compare.py
python -X utf8 -B narrow_cancel.py
python -B tables.py
python -B mem_probe.py
python -B dst_anchor.py
python -B critic_probe.py
& $py -X utf8 -B sv_eval.py
& $py -X utf8 -B archive.py
```

[Raw traces](traces.jsonl) list mode, split, language and records. Join one-based turn n to the generated stream. [Probe data](comparison.json) records controls, negatives, before/after values and revised traces. The counterexample generator prints results for comparison with dst_results.json. Keep [D5.3](../ri5/verification.json) and both rate-limit records intact.

Final checks on the research branch: 20 RI-6 passes and one expected failure, 18 RI-5 passes, Ruff lint and format clean, 26 numbered documents and no missing relative file links. D5.3 replay reports 30/40.
