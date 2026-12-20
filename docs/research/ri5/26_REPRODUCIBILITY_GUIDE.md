# Replay safely

Use a disposable checkout on Python 3.12.2. From docs/research/ri5 install requirements.txt in a clean environment. Google dependencies may instead use a separate virtual environment as in the original run. Use UTF-8 and keep assertions enabled.

~~~text
python -B registry.py
python -B audit.py
python -B data/validate.py
python -B qwen/audit.py
python -B extraction/probe.py
python -B editing/probe.py
python -B memory/probe.py
python -B memory/stress.py
python -B security/probe.py
python -B security/stress.py
python -B operations.py
python -B round2.py
python -B independent_m2.py
python -B -m unittest discover -s editing
python -B -m unittest test_cues test_provider provider_checks
ruff check .
ruff format --check .
~~~

In the original run system scikit-learn 1.6.1 handled operations and cue tests. The isolated SDK environment ran test_provider and provider_checks. Add -X utf8 on Windows. The inventory needs Git history at 739716d. The timings file varies. Check the registry before regenerating files. The optional original-component invocation requires separately staged licensed upstream files as described in 09 and RI2. The checked-in component observations need no credentials. Never run the provider for an offline replay.

Initial SQLite tests failed at teardown six times on Windows with WinError 32. Explicit connection closing resolved the file locks. Ruff identified formatting, import and conversion issues, and exception handling needed to protect against sensitive upstream messages. The adapters intentionally redact exceptions. Network activity and credentials remain excluded from tests. See 03 for the local-only operator.

## Offline Helium evidence check

From RI5 run the following commands in the isolated SDK environment. No network, local credentials or private journal required.

~~~text
python -X utf8 -B replay_helium.py
python -X utf8 -B -m unittest test_provider provider_checks test_helium
~~~

The replay rebuilds four request identifiers from the frozen cases, model ID and SDK version, checks order, completion and schema, then compares exact ordered arrays ignoring case and outer whitespace. The checked-in responses contain only synthetic predictions and usage. A digest checks linkage to the input, not provider authenticity. Do not rerun live dispatch to reproduce these metrics. The private operator can rescore the existing journal with python -B score_live.py.
