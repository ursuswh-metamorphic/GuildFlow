# Replaying RI-4

From docs/research/ri4 on research/ri4-toeg-guided-requirement-intelligence. Standard library Python 3.12 for main replay. Use UTF-8 mode on Windows. Keep the original directory intact, run in a disposable checkout. Never use python -O. Read [limits](09_DATASET_SPECIFICATION.md) before analyzing.

~~~sh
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
ruff check .
ruff format --check .
~~~

The private key here means a local annotation file, data/test.jsonl, never a credential. Its digest is public, individual rows are excluded from Git. A public reader can replay all labeled dev and validation traces, verify holdout prediction bytes, aggregate project counts and bootstrap. Only a custodian with the original key can reconstruct every test comparison from labels. On that machine run data/validate.py without --public and replay with score.py test without --freeze. Replays use frozen immutable predictions and report the result for every turn. The label-audit script CLI covers dev/val only. Use results/registry.json for sensitivity. The [scorer](score.py) reuses the RI3 state reducer. It cannot establish semantic equivalence or human consensus.

Component scripts have isolated working assumptions, see [CPU ledger](13_COMPONENT_EXPERIMENTS.md) and each linked report. Graph timing varies. Do not overwrite archived benchmarks with exploratory reruns. Component files are generated from local fixtures. No external API is needed.

## New authorized replication only

Do not rerun a consumed holdout as a new comparison. New compute requires a separate budget. Use a fresh scratch directory and a new dataset. Historical sessions were controlled by Colab CLI 0.8.1 in Ubuntu WSL, no mounted Drive. A T4 ran Python 3.13.18, Torch 2.14.1+cu130, transformers 4.57.3, bitsandbytes 0.48.2 and accelerate 1.12.0. Reuse [RI3 model setup](../ri3/21_REPRODUCIBILITY_GUIDE.md) with the new dedicated session name. Load setup then compact from RI3. No executable model completion. The transfer script emits fixed runner source and reindexed speaker/text pairs in base64 only. Verify the session name in each launcher and set COLAB_BIN to the authorized CLI. Monitor usage and stop that session on completion or budget cutoff.

The actual recorded sequence used bash launch.sh dev B1 B0 B2 B3 H1 H2 H3 H4 H5, then dev C0 C2 and dev R1. Only the final registered cohort may be sealed. In a new study create empty runs and results directories, freeze with score.py dev --freeze, commit the validation lock, run only the listed arms via launch.sh val, repeat for validation then launch.sh test. The lock protects content digests and refuses duplicate local runs. It is not access control or remote attestation. The CLI launcher also refuses an existing destination in the kernel. Offline postprocessing scripts do not alter model configuration. Never feed human or model labels back into a generation prompt.

## Operational record

Initial Python inspection with the legacy Windows encoding failed. UTF-8 source reading corrected it. A whitespace check flagged trailing empty lines and Ruff flagged import, dictionary and context-manager style. Corrected before release. The WSL mount warning did not prevent access to this checkout. T4 model loading dominated startup. Greedy generation ignored sampling flags. CLI progress messages and temporary connection checks are not counted as model calls. An early scheduler was configured for nine arms and then eleven. After registering additional development variants the complete-cohort assertion stopped early locks. Partial cohorts must never seal or initiate evaluation.

## Completed verification

The final release used Python with -B from this directory. The public replay commands above and full local data/validate.py passed. All 18 full runs passed row-level replay. Twelve development and four validation runs also passed independent/check.py. The 26 prior oracle rows matched. Six release tests, one targeted guard test and four patch tests passed. Ruff lint and format checks passed. The public annotation key is withheld by design. No full product suite was run for this isolated slice.

Additional commands for recreating the post-lock tables in a scratch copy:

~~~sh
python -B unwrap.py
python -B invariants.py dev
python -B invariants.py val
python -B summaries.py
python -B audit_delay.py
~~~

Only the local evaluator can also run invariants.py test. The first delay audit imported the Colab-only module before the local model-path bootstrap. Moving that import after the offline loader fixed it. For future replications use POSIX-relative paths in all digests. If sealing on Windows normalize separators in serialized file names before transfer. The validation transfer initially stopped on backslashes, before any validation inference. Its path-only correction kept every hash. The Ubuntu test lock used forward slashes. Test results were computed once under that lock.

No production keys or deployment resources were required. The saved model artifacts include generated strings. Never execute them as code. The GPU and CPU controls intentionally have different clocks, field targets and input privileges.
