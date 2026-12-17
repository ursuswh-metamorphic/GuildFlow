# L1 · real mixed-scope pilot and L2 offline challenge

Owner approval covered only the two exposed synthetic development cases in [v4](cases-v4.json), with a US$0 paid budget on the previously owner-confirmed Groq Free Plan. **12/12 requests consumed. Do not rerun.** No retry, fallback, other provider, paid upgrade or transmission of labels, PDFs, upstream corpora or project records. The API key stays in the operator's private configuration. The budget field is a declared constraint, not an independent billing statement.

## What ran

One case at a time, product then atomic, export then billing. Real structured responses from openai/gpt-oss-120b via https://api.groq.com/openai/v1, prompt guildflow-intelligence-17. Source fab240ef029b2e94d164b15d4678af5536d6ba04, runner file SHA-256 2cd4fcd5abad10afb8929bcf8cd88844ddcb13fcfc5236bb2ae1e7dd2fd397a1 matched ledger. The checked local reasoning setting was low. No explicit temperature or seed. Strict JSON schemas, 1,600 completion token limit (1,000 ground/when), 24,576 bytes, estimated input plus completion gate 7,200 per request, 86,400 estimated total. 65 s between starts, append and flush reservation before HTTP. First error stops the batch. The budget estimate is heuristic.

* Product invoked run_analysis with synthetic_context through the actual StructuredProvider, extraction, grounding, graph, timing, composition and policy. No HTTP application route, DB assembler, account, worker, UI, signer or real project. ScopeFinding is collective even with separate extracted items.
* Atomic used only discussion to split actions and then one batch with both sources to check request support and signed scope. Exact quote substring and full unique ID coverage checks. The same backbone is used twice. No independent expert review, no negotiation output. An exact substring can still contain multiple requirements.
* Both arms start with the same synthetic case hash. Specific stage payloads, tasks and output schemas differ. Each product case involved two additional mediation calls. No causal quality or cost advantage can be inferred for equivalent workloads.

## Actual observations

[Sanitized trace](runs/free-v1.json) contains input hashes, stage sizes, per-arm token totals, times, match indicators and half-open character offsets. Values below use literal normalization by case folding and trimming outer spaces and periods. One prediction gets at most one match.

| Case and arm | Calls | Input / output | Request latency ms | Deliberate pacing ms | Wall ms | Observation |
|---|---:|---:|---:|---:|---:|---|
| export product |4|4565 / 1308|6344|190313|196687|Two items, CSV and PDF mentioned separately, neither literal. One CONFLICTING label. |
| export atomic |2|1241 / 413|2671|127235|129906|Two literal matches. CSV IN_SCOPE, PDF CONFLICTING. |
| billing product |4|4528 / 1528|5843|254423|260282|Two literal matches. One CONFLICTING label even though the second action is an explicit exclusion under this rubric. |
| billing atomic |2|1233 / 263|2047|127079|129141|One merged item, OUT_OF_SCOPE. The request span covers both actions and the signed span covers both clauses. |

All 12 completed, zero failed. Complete provider usage 11,567 input + 3,512 output = 15,079 tokens. Aggregate 16,905 ms request latency, 699,050 ms intentional delay and 716,016 ms arm time. The pacing time in later arms includes waiting since the preceding arm. No independent measurement of energy, CPU cost or invoice.

**First failure.** In product both cases had a signed-only citation on the first candidate and a discussion-only citation on the second. All four were rated SUPPORTED. A signed-only citation cannot by itself show that a change was requested. Each collective decision had one signed citation. Human review remained required and accepted obligations were empty. The schema cannot encode the two independent results. Topic mentions are a post-hoc diagnostic, never semantic scoring credit.

Atomic split passed request checks for all three items. In export, offsets [0,10) and [15,25) align with distinct requested actions. Signed intervals [0,11) and [12,30) support the positive and prohibition readings. In billing the failure occurs before verification. [0,35) maps to both actions, [0,42) to the whole contract. The second stage validated the supplied single ID and did not restore the missing boundary. Mark the two component decisions missing and the merged output extra. The source and the explanation of model behavior are separate. One draw cannot distinguish prompt sensitivity from sampling or model limitations.

| Strict literal measure, four expected actions | TP / FP / FN | Precision | Recall | F1 |
|---|---|---:|---:|---:|
| Product |2 / 2 / 2|.500|.500|.500|
| Atomic |2 / 1 / 2|.667|.500|.571|

These are two authored cases, not meaningful estimates of generalization. The product paraphrase penalty precludes interpreting its two unmatched export items as confirmed semantic errors. Atomic scope among aligned items matched 2/2, but only 2/4 expected pairs were recovered. Counting extra and missing items, IN_SCOPE has TP 1, FN 1, CONFLICTING TP 1, OUT_OF_SCOPE FP 1 and FN 1. Across those three present classes macro F1 is .556. No ambiguity/unknown examples, no independent adjudication. A per-atom product scope score is undefined. No label copied across rows.

## L2 · why a deterministic split is insufficient

After observing billing, replayed all three public atomic intervals against the frozen inputs and seven new authored probes. [Output](runs/boundary-v1.json). Both a conjunction flag and a separate-clause check identify the merged billing span and leave both export spans alone. Across the extra probes, flagging all conjunctions catches 4/4 intended splits with three false alarms. Matching parts to separate clauses catches 3/4 with one false alarm. The latter misses a coordinated sign-in/sign-out action and would flag two joint conditions of a single action. No model outputs changed, no second live attempt. This is post-hoc failure analysis. Neither flag is an acceptance rule.

## Audit and decision

From backend, python -m scripts.research_summary reads the existing operator-only ledger with ACL and hash-chain checks and no provider call. The exported object was independently regenerated and compared equal. The ledger chain checks consistency relative to the published head. It is not provider attestation. Private generated prose stays local. Anyone with the repo can run python -m scripts.research_boundary and python -m pytest -q tests/test_research_free.py tests/test_research_boundary.py without a credential. The live runner was invoked once via python -m scripts.research_free --approved-free-export-billing. That command records history only, with no authorization for a new run.

**REVISE_AND_RETEST.** Preserve the current human gate. Require a separately judged omission/merge challenge before changing the public scope schema. Do not promote the batch verifier on the basis of successful JSON or 2/2 conditional correctness.
