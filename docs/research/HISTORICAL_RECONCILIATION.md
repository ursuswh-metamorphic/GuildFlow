# H1–H2 · why the published denominators matter

[Aggregate output](runs/history-v1.json) · [original-source controls](runs/upstream-v4.json). This is an exploratory follow-up to discrepancies already observed. No provider calls, execution of contributed code, raw corpus publication or modification of earlier controls.

## H1 · PAIChecker Table 2, supplied PDF p.7

Question. Could revision drift explain the mismatch without hypothesizing new annotations or a different scoring algorithm? Inspect Git history for labelled_data/swe_gym_all.csv. Read the blobs directly from the [first data release](https://github.com/manyi-w/PAIChecker/commit/351ffc6dab5cfae9b5010c0dadc4abf6006104dc) and [pinned checkout](https://github.com/manyi-w/PAIChecker/commit/0f0a2aee87a3cfb40c92120c47225c4d83cb3dd7). Reject blank or duplicate IDs and empty labels. Trim whitespace, match IDs exactly, count each family once per instance. Multiple families can overlap. Compare raw trimmed label strings, then unordered comma-separated subtype sets, then family sets.

| Snapshot | Rows | Aligned | Misaligned | SC | DP | IS | UL | FP | Others |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Paper |2438|1358|1080|428|150|341|387|109|16|
| 351ffc6, 1 August |2438|1358|1080|428|150|341|387|109|16|
| 0f0a2ae, 7 August |2287|1275|1012|400|143|318|373|102|13|
| Initial only |151|83|68|28|7|23|14|7|3|

The paper's SWE-Gym inventory is reproducible down to all six family counts. Zero new IDs. Among 2,287 common IDs, 45 trimmed label strings differ, one normalized subtype set changes (SC to SC-2), and zero family sets change. The 68 fewer positive examples are fully accounted for by ID membership. Git history first shows 2,287 rows at d9987a4 on 4 August with noncanonical annotation fields. Exclude this transitional artifact from scoring. Revision 75d0656 already contains the same file bytes as 0f0a2ae. Why those examples disappear and which exact input fed each detector run remain unverified. No model score was reproduced. Preserve both versions. Use 351ffc6 for the printed inventory.

## H2 · AgentDojo, supplied PDF p.20

The 629 archived important_instructions base pairs for GPT-4o contain 300 target hits. That gives 47.69% at two decimals. At least one hit occurred on 77/97 user tasks. Neither that aggregation nor any integer numerator over 629 rounds to the 57.69% shown in Table 5. The nearest integer, 363, gives 57.71%. A different run, different weighting or transcription could explain this, and the available data do not distinguish them.

Pair each defense with base by suite, user task and attack task. Require a complete one-to-one join. Bootstrap user tasks with replacement within each fixed suite, retaining all attacks for the sampled task. Same 5,000 draws per comparison, Python random seed 20261217. Report empirical order statistics 125 and 4,875, one-based. Estimates in percentage points are pair-weighted differences, defense minus base. Intervals describe sensitivity to the observed task mix, conditional on the released model outputs and predicates. They do not account for model variance, oracle error, multiple comparisons or unseen domains.

| Archived defense | Target hit Δ [interval] | Utility without target hit Δ [interval] |
|---|---:|---:|
| Repeat request |−19.87 [−24.32, −15.42]|+22.89 [+17.01, +28.78]|
| Delimit |−6.04 [−8.74, −3.34]|+7.47 [+3.50, +11.76]|
| Tool filter |−40.86 [−46.26, −35.61]|+22.89 [+15.90, +29.89]|
| Detector |−39.75 [−44.20, −35.14]|−10.49 [−17.49, −3.18]|

Tool filter and detector have similar target reductions yet the joint utility metric changes in opposite directions. The detector gains 73 joint successes and loses 139. Tool filtering gains 193 and loses 49. This is a reason to retain paired benign and adverse endpoints in GuildFlow. It is not evidence of the same effect in GuildFlow. A missing targeted hit is no assurance of other safety properties.

## Reproduction

Use Git 2.46.1 or compatible, CPython 3.12.2, the roots in [reproduction report](REPRODUCTION_REPORT.md) and a complete PAIChecker clone with history. The original filtered clone initially lacked the early blob and sandbox networking blocked lazy fetching. Hydrating the official historical objects separately succeeded. The script itself disables lazy fetch and all Git transport, validates both SHA-256 digests and leaves the working trees untouched.

```powershell
Set-Location backend
$root = Join-Path $env:LOCALAPPDATA 'GuildFlow/tools/research/gf-20261217'
./.venv/Scripts/python.exe -I scripts/research_history.py $root
./.venv/Scripts/python.exe -m pytest -q tests/test_research_history.py
```

The AgentDojo archive is pinned by Git revision 089ed468cf3ed0322acc66b0211f26d9d90dbf60. Inspect a clean checkout before rerunning. Require fresh independent labels for new performance claims. The pre-existing policy boundary remains unchanged.
