# ReqLens · evidence before scope

Chakraborty, Laddhad and Ghosh, [AACL demo](https://aclanthology.org/2026.aacl-demo.10/), supplied proceedings pp.74–81, inventory R. [Source](https://github.com/pld4kor-dot/ReqLens/tree/17630ea3150a86c1183346611564095254d5c346). All eight pages examined, including Appendices A–C. See [source matrix](../METHOD_CORRESPONDENCE_MATRIX.md) and [replay](../runs/upstream-v4.json).

## Claim and reconstruction

Sections 1–3, pp.74–76, Fig.1 and Table 1 locate the contribution in orchestration. Modular prompting and retrieval are precedents. Retrieval gives the verifier candidate context, not a guarantee. The model is not trained here. The output is a reviewed specification derived from documents rather than a rights instrument.

    files → normalize → offset/speaker/section spans → index
    spans → extract candidate text, references, questions
    for each candidate retrieve evidence, assess entailment / contradiction / insufficient
    separate failed candidates for review
    supported → classify → ambiguity → candidate pairs → consistency → trace links
    present evidence, edges and issues to reviewer
    persist decisions, elicit unresolved facts, compose approved subset
    change → match requirements → selected links up to 2 hops

Sections 3.1–3.4 specify GPT-5.5-mini on Azure, endpoint default decoding and text-embedding-3-large, k=3. Fig.2 p.77 and Fig.3 p.81 show evidence and review before export. Table 6 keeps unresolved app-plus-web versus web-only interpretations out of the document. Section 4 describes one contradicted candidate. These are different stages of resolution.

## Three materially different paths

* Application. Under ReqLens/src/reqlens, ingestion/chunking.py chunk_document defaults to 600 target tokens and 100 overlap. api/routes_review.py run_pipeline calls agents/orchestrator.py run_full_pipeline at line 133. The latter runs extraction then reads persisted candidates, initializes empty questions, calls assess_candidates, zips assessments to candidates and promotes entailed pairs. The later agents consume those requirements. The consistency call gets requirement text, not the graph object in Table 1. Traceability precedes status update. Lines 192–200 write accepted status without an intervening human action on this route. This does not imply that every UI path auto-approves. The separate service promotion path records pending review. Composition is separate. Inspect order and equal cardinality before trusting zip.
* Agent. evidence_agent.py resolves linked spans first and otherwise searches with default 5. dependency_agent.py uses all pairs through 20, otherwise filters toward 50 with threshold 0.3. Low-similarity cross-domain constraints can disappear. Pair enumeration can cost O(n²) before pruning. ImpactAgent.analyse_impact uses limited graph context and inference. A two-hop deterministic traversal on this path is unverified.
* Evaluation. ReqLens_evaluation/src/reqlens_eval/adapters/reqlens.py lines 100–113 use 1500 characters with 150 overlap. Lines 224–227 and 498–517 prelink up to 8 spans. Lines 285–297 send non-entailed cases to uncertain for adjudication. Track 2 uses extraction, consistency and filtering, dropping both sides of contradictions and later duplicates. execution/orchestrator.py lines 274–286 call judge_all_seeds. The §5.2 registry-first description alone cannot identify exact judge volume. No evidence that current defaults were the paper run settings. Requests depend on batches, candidates, embeddings, escalations and retries. Five configurations are not equal-cost by construction.

## Numerical checks and critique

Sections 5.1–5.3 pp.77–79, Tables 2–3, Appendix A eq.1. Seven PROMISE and six PURE projects enriched with 39 synthetic artifacts. Track 1 shuffles known candidates, Track 2 introduces defects before extraction. Counts reproduced from artifacts, 544 gold plus 106 unsupported, 65 duplicates plus 65 contradictions. The reviewed chunker returned lengths 1500,1500,301 on 3001 characters. No live generation or judge replay.

Authors report project means after five runs each. Rejection, retention, filtering percentages are 99.2/97.0/72.5 full, 99.4/93.7/59.4 direct, 88.0/90.9/66.3 modular, 0/100/74.8 without evidence and 99.0/97.2/58.3 without consistency. The no-evidence control accepts everything on Track 1. It does not estimate quality of a free-running extractor without a gate. Rejection complements UAR, retention complements GRR, filtering complements DLR. Projects have unequal denominators. Aggregate improvements are descriptive. Request budgets and per-seed judge outcomes remain unverified.

Recalculation of Table 5 p.81 gives medians 4, 4.5, 5, 4.5. Table 4 p.79 lists 4.25, 4.5, 4.75, 4.5 as medians. They equal arithmetic means of the printed ratings. Four reviewers cannot establish industrial accuracy. Section 7 acknowledges implicit evidence and specialized vocabulary. Appendix C calls for access control.

GuildFlow should preserve verified quotes, separately test completeness, and distinguish explicit requests from active signed coverage. Neither model agreement nor automatic status transfer is appropriate for funded terms. The v4 splitter tests segmentation sensitivity only. A blinded comparison of fixed candidate evidence and separately generated candidates is still needed.
