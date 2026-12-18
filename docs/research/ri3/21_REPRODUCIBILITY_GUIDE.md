# 21 · Reproducibility guide

Work from docs/research/ri3 on the RI-3 research branch in a disposable checkout. The labels and original pilot are immutable. Do not run against product services. No signing, RPC, paid provider or remote model is needed to audit saved results. The saved test has already been consumed if configs/lock.json and results/paired.json exist. Never tune against these predictions.

## Local replay

Python 3.12.9 and the standard library suffice for saved inference review. Check the tracker, blind transfer projection, hash manifest, oracle and negative controls. Generate blank packets at a **new** path. See [instructions](analysis/ANNOTATION.md).

~~~sh
python -B datasets/bias.py
python -B -m unittest discover -s tests
python -B -m unittest discover -s implementations
python -B analysis/boundary.py
python -B analysis/review.py
python -B analysis/blind.py /tmp/new-ri3-packets
python -B experiments/evaluate.py predictions/*.json
python -B experiments/provenance.py
python -B analysis/diagnose.py
python -B experiments/registry.py
python -B analysis/tables.py
python -B analysis/pair_audit.py
ruff check .
ruff format --check .
~~~

The wildcard requires a shell that expands paths. In PowerShell pass (Get-ChildItem predictions/*.json).FullName instead. Some scripts regenerate the same files, so use a disposable copy. The primary metric implementation is [evaluate.py](experiments/evaluate.py), with [source and output hashes](results/registry.json). Re-run [controls.py](experiments/controls.py) with dev, val or test as a separate argument for RI-2 adapters, oracle and empty trajectories. The historical baseline itself stays in ../ri2. Rescoring checks prompt-independent parsing and state transitions. It cannot reproduce exact GPU latency or independently validate semantic labels.

The retrieval scripts require scikit-learn 1.8.0, NumPy 2.3.5 and SciPy 1.16.3. Follow [memory replay](analysis/MEMORY_REVIEW.md), then run python -B analysis/contrast.py and python -B analysis/learned.py. For external assets see [FLAN](analysis/atom.md) and [JSON Schema](analysis/schema_review.md). No upstream source, downloaded dataset, credential or checkpoint is committed.

## Optional authorized Colab reproduction

Requires owner authorization for GPU units and synthetic text transfer. Use Google Colab CLI 0.8.1 on Linux and an isolated, standard Tesla T4 session. The original session was gf-ri3, the resumed run used gf-ri3b. Use a new unique dedicated name in a scratch runner. Do not mount Drive. Do not send benchmark labels, assessment metadata, case IDs, local credentials or private project context. The setup command emits only reviewed code, demos and configuration. The model has no tools. Session allocation, login and shutdown are operator actions. Explicitly verify the active session count and usage after stopping.

Install transformers==4.57.3 bitsandbytes==0.48.2 accelerate==1.12.0 before importing the model. Colab already provided matching torch, see [09](09_MODEL_SELECTION.md). The setup output is Python authored in this repository. Review before sending it to a remote kernel. In a research copy with empty output paths:

~~~sh
python3 experiments/pack.py setup | colab exec -s gf-ri3b --timeout 600
python3 experiments/pack.py compact | colab exec -s gf-ri3b --timeout 120
bash experiments/run.sh dev direct current select
bash experiments/run.sh dev compact zero gate
~~~

For other completed runs use only the split and mode names recorded in registry.json. Each batch downloads raw text, prompt hashes, decoded events, environment, token counts and timings. Actual files are the execution record. Preserve any earlier failed attempts separately. Do not authorize test inference from this guide. For a new study precommit the protocol, score validation, generate a new lock once with python -B experiments/registry.py --lock and verify the chosen pair before any new test transfer.

## Operational incidents

An initial GPU command could not find prompts/examples.json because each CLI execution resets its current directory. The launcher now explicitly sets the directory each time. The Windows process restart interrupted the first working session after three complete downloaded runs. Only recovered artifacts count. A fresh login was needed because the temporary in-memory keyring was lost. The previous session was verified inactive before resuming. The WSL fstab diagnostic did not block the project mount. Environment restart, model download, incomplete runs and session idle time are not included in generation latency. A detached worktree ownership check prevented desktop linking. No Git trust policy was changed.

## Final offline verification · 18 December 2026

From this directory with the completed archive, the following PowerShell replay passed. All 27 prediction artifacts were rescored under three state policies, including the 15 GPU runs. The archive tests recheck digests, selection, one-use protection, replays and paired bootstrap. Twelve research tests and five tracker tests passed. Ruff lint and format verification passed. The bias probe counted 33/37/94 turns and the offline link check found no missing local Markdown targets. No product suite or new chain/network test is implied.

~~~powershell
python -B experiments/evaluate.py (Get-ChildItem predictions/*.json).FullName
python -B experiments/provenance.py
python -B analysis/diagnose.py
python -B experiments/registry.py
python -B analysis/tables.py
python -B analysis/pair_audit.py
../../../backend/.venv/Scripts/ruff.exe check .
../../../backend/.venv/Scripts/ruff.exe format --check .
python -B -m unittest discover -s tests
python -B -m unittest discover -s implementations
python -B datasets/bias.py
~~~

The pair audit is exploratory and separate from the frozen scoring protocol. To verify the lock without replaying the model use the archive tests. The pre-transfer check intentionally refuses another run when predictions exist.
