# PAIChecker · PR–issue alignment and the limit of a positive verdict

Wang, Xu and He, *PAIChecker: Uncovering and Checking PR-Issue Misalignment in SWE-Bench-Like Benchmarks*, supplied [v2](https://arxiv.org/abs/2607.28587v2) 4 Aug 2026, inventory P. Reference [13] on p.12 points to [manyiResearch](https://github.com/manyiResearch/PAIChecker), which redirected to [manyi-w](https://github.com/manyi-w/PAIChecker). Title and attribution matched before the fresh clone. PDF page indices.

## Problem, mechanism and measurement

Sections 1–2 and Table 1 pp.1–4 ask whether a reference PR forms a sound benchmark task given only the original issue. Verified has overlapping classes. SC covers multiple issues, extra features, unrelated fixes and extra patches. DP is a defect or incompleteness needing later repair. FP completes or repairs earlier work. IS covers supplementation or changed problem definition. UL covers exact test literals missing from the request. Follow-up chronology matters. An appropriate real-world contribution may be a poor standalone benchmark. Filtering changing agent rankings (Fig.3 p.4) does not quantify project quality.

    issue + discussion → detect missing reproduction, observed or expected behavior and revisions
    issue + PR text + tests → scope expansion, unexplained literal
    linked merged PR chronology → earlier or later dependency
    labels + suspicious clues → coordinator veto plus possible Others
    retrieved source around changed hunks → reject unsupported surviving labels

Figure 5 p.6, §§3.1–3.3 pp.6–7 constrain Phase II to removing predefined labels or adding Others. Phase III can only remove. Negative results therefore depend on earlier recall. A literal must be fixed, absent from the issue and meet the assertion conditions. Code validation reads surrounding implementation. This is not an independent functional suite. The multi-agent method builds on general agent tooling. Its specialization, evidence partition and restricted synthesis are consequential.

## Source discrepancies

src/run/paichecker.py main configures model caching, calls the agent and writes output. src/agents/multi_agent.py run checks cache, then _run_tier1 serially dispatches all three, with retries and missing-output failure. _coordinator_synthesize uses prompt templates. _run_tier2 passes labels to the validator. A missing final result falls back to coordinator text (223–229). src/config/multi_swe_detector.yaml around 511–522 immediately returns clean on a clean coordinator. Veto semantics are prompted, not a typed subset proof. A recovery-only smoke parsed duplicate SC, DP and UNKNOWN and deduplicated to SC, DP, UNKNOWN. This demonstrates permissive recovery parsing only. It says nothing about the prevalence of invalid outputs. No dynamic upstream runner was invoked. src/environments/local.py uses host shell and environment, incompatible with the isolation requirement.

## Evidence check and critique

Table 1 p.2, Table 2 p.7 and §4.1 report double annotation with third adjudication and κ 0.91 binary / 0.86 detailed. CSV recount confirms 68/500 Verified after excluding three empty labels, 73/300 Multilingual. SWE-Gym has **1012/2287** labelled misalignments in this checkout vs **1080/2438** in print. [Historical recount H1](../HISTORICAL_RECONCILIATION.md) reproduced every printed family count at the initial 351ffc6 release. The later file lacks 151 previously present IDs, including 68 misaligned. Shared IDs retain the same family sets. This resolves the denominator difference, while the exact inputs to each detector run remain unverified.

Sections 4.2–5.2 pp.8–10 compare zero/few-shot, reasoning and four agent baselines across GPT-5.3 Codex, Qwen 3.5 Plus, Gemini 3.1 Pro Preview and Claude Sonnet 4.6. Tables 3–5 separate binary accuracy/F1 from exact seven-label sets and macro performance. Gemini full 92.12% accuracy, 84.66% exact. Removing coordinator gives 87.41/77.44, validator 88.97/79.00, PR scope analyzer 73.26/61.16. The latter exact score is lower than removing all three (64.78). Effects are not additive. More retrieval, steps and cache history confound generalization. Section 6 p.11 reports 42–59k tokens per instance and 16 confirmations among 17 responses to 78 reports from 200 PRs. Response selection prevents extrapolating 94% precision to all PRs.

GuildFlow requires versioned signed criteria and provenance. A hash can be authentic, a support statement semantically overstated and a real test irrelevant at once. Our partial/full, wrong revision, unrelated, failed and forged controls test that distinction. No live PRs, repository grant, reviewer or outcome claims. A later paired study needs frozen authorizations, comparable text/diff/history access, criterion-specific mutation tests and blinded adjudication.
