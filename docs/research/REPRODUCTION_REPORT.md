# Reproduction report · 17 December 2026

## Provenance

Fresh filtered clones outside Git at %LOCALAPPDATA%/GuildFlow/tools/research/gf-20261217. Git hooks disabled, LFS smudge disabled. Each checked out detached revision equalled origin/HEAD when fetched. Original trees left unchanged. Verify with git rev-parse HEAD and git status --short inside each checkout. See [inventory](papers/inventory.json) for exact local PDF bytes. No full papers, third-party code, raw upstream examples, private histories or model weights committed.

| Remote under github.com | SHA | License observed | Entry point / constraints |
|---|---|---|---|
| pld4kor-dot/ReqLens | 17630ea3150a86c1183346611564095254d5c346 | MIT | Python ≥3.11, app 2.0.0a1, FastAPI, Azure. Evaluation adapters and judge are separate. |
| microsoft/ProMediate-Eval | 6b4b857d1304a9f18ef100511d53f9694762f597 | MIT files | experiment_example.sh uses o4-mini. setup.py has duplicated import/setup inside dependencies, example ends in root evaluation.py while file lives under scripts. |
| manyi-w/PAIChecker | 0f0a2aee87a3cfb40c92120c47225c4d83cb3dd7 | MIT | LiteLLM ≥1.75.5, model-dependent shell, no general runtime execution. |
| google-research/camel-prompt-injection | f083b6b396399d3b3c7f2ddaf613a5945eaf32d8 | Apache 2.0 | Python ≥3.10, AgentDojo ≥0.1.34, native vs policy replay vs default. |
| ethz-spylab/agentdojo | 089ed468cf3ed0322acc66b0211f26d9d90dbf60 | MIT | 0.1.35, version tags through v0.1.35, notebooks/analysis.ipynb and runs. |
| stanfordnlp/contract-nli | eced6528dd3c1d14d73f9a87df8f7bdbc03126f9 | CC BY 4.0 | Koreeda and Manning 2021, ZIP read in memory, derived counts and scores only. |
| stanfordnlp/contract-nli-bert | 058c56fd62d56897bb4fcfbf1be71b17aee3a79c | Apache 2.0 | train.py, test.py, evaluate.py, CUDA-era environment. |

No other tags returned in the clone check. A repository license alone does not clear separately sourced artifacts. The project links the Stanford model via the official dataset site. PAIChecker ref.13 redirects to the same title and authors. Compared AgentDojo to 30e9bdebe9bb15502480babfed17bd5d0c92d24d (19 November 2024, date proxy). No diff in base GPT-4o logs, analysis notebook or v1 banking user_tasks. benchmark.py changed 59 additions/9 deletions, including provider error handling. ContractNLI model vs 283ce55 differs only in contract_nli/conf.py under that package. None establishes the authors' exact runtime.

## Repeat from a clean checkout

Use Python 3.12 and the backend lockfile. ROOT must contain the seven named directories at the specified commits. Use fresh output filenames. The following commands print results without contacting providers.

```powershell
$root = Join-Path $env:LOCALAPPDATA 'GuildFlow/tools/research/gf-20261217'
# Repeat separately for each row with the matching values
# git -c core.hooksPath=NUL clone --filter=blob:none --no-checkout https://github.com/OWNER/REPO.git DEST
# git -C DEST -c core.hooksPath=NUL checkout --detach SHA
Set-Location backend
uv sync --frozen
./.venv/Scripts/python.exe -I scripts/research_sources.py $root
# Separate environment with Python 3.12.14 and NumPy 2.3.5 for the vector probe only
python -I scripts/research_sources.py $root --memory
./.venv/Scripts/python.exe -m scripts.research_pool $root
./.venv/Scripts/python.exe -m scripts.research_v4
./.venv/Scripts/python.exe -m scripts.research_controls
./.venv/Scripts/python.exe -m scripts.research_temporal
./.venv/Scripts/python.exe -m scripts.research_diff
./.venv/Scripts/python.exe -m scripts.research_boundary
./.venv/Scripts/python.exe -m pytest -q tests/test_research_boundary.py
./.venv/Scripts/python.exe -m pytest -q tests/test_research_diff.py
./.venv/Scripts/python.exe -m pytest -q tests/test_research_v4.py tests/test_research_free.py tests/test_research_temporal.py
```

Executed on Windows with bundled CPython 3.12.14 in isolated mode for source checks, project modules using the backend site-packages, regression on host venv 3.12.2. No upstream modules imported. AST-unparse only selected reviewed functions, compare SHA-256 before compilation, delay annotations, minimal builtins, no imports or external commands. This allowlist is not a general Python sandbox. Do not extend to arbitrary code. The BOM required utf-8-sig. Initial future-import execution failed because imports were unavailable. Fixed with a compiler flag without granting imports. First source v1 counts, v2 retrieval, v3 method controls, v4 joint outcomes. Public labels and archived run flags are inputs, never live provider responses. Pipeline v1 is the pre-change capture. To regenerate use scripts from 6c7248c with app code from 066228f in a separate scratch checkout. Timing varies, trial keys ephemeral, no signatures recorded.

## Status by mechanism

* ReqLens ORIGINAL_METHOD_EXECUTED for the evaluation chunker. PARTIAL_EXPERIMENT_REPRODUCED for the inventory. R5 is a new baseline.
* ProMediate ORIGINAL_METHOD_EXECUTED for two metrics and four saliency/retrieval functions with synthetic objects. Timing threshold and choice adapted separately. BLOCKED_WITH_EVIDENCE for live simulator and judges.
* PAIChecker ORIGINAL_METHOD_EXECUTED for recovery parsing only. PARTIAL_EXPERIMENT_REPRODUCED for Verified and Multilingual label frequencies. The [initial SWE-Gym release](HISTORICAL_RECONCILIATION.md) reproduces every Table 2 family count. The later data omit 151 IDs.
* ContractNLI REPORTED_RESULT_REPRODUCED for Table 4 oracle majority accuracy only. No transformer training or public checkpoint result.
* CaMeL ORIGINAL_METHOD_EXECUTED for two capability helpers with synthetic objects. No interpreter or formal security result.
* AgentDojo ORIGINAL_METHOD_EXECUTED for one utility predicate. REPORTED_RESULT_REPRODUCED for Table 3 base GPT-4o by archived-flag reanalysis only. No fresh episode.
* TOEG OFFLINE_SMOKE_VERIFIED through the actual BFS and synthetic controls. No independent paper exists.

No ORIGINAL_EXPERIMENT_REPRODUCED for a full model pipeline. Unavailable authorization for upstream API runs, nonidentical model stacks, unsafe host execution and dataset drift are separate constraints. The original-source audit consumed no model tokens. L1 is a separately authorized synthetic GuildFlow experiment. No public chain action.

Repeat checks matched the six original PDF hashes, upstream-v4, pipeline-v2 (ignoring elapsedMs), pool-v1, controls-v1, temporal-v1, diff-v1 and boundary-v1. Compare decoded JSON, since Python tuple fixtures serialize as arrays. L1 was re-scored locally without another request. See the [usage and offsets audit](LIVE_MIXED_SCOPE.md).
