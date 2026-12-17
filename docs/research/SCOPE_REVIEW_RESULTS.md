# Does a separate scope check recover merged actions?

17 December 2026 · Baseline d201825fef1dfedfaaef9c7d78b9336ed8da1260 · Advisory only

**On three known discussions the verifier recovered one of five actions when given grouped text and five of five after local separation.** It did not flag either merged case for review. Supply the wrong unit and even a separate call may confidently classify the whole sentence. This is a diagnostic on written examples, with a change in available information. It cannot establish a causal effect, field accuracy or consent.

## Observations

The [six discussions](scope-l3.json) include ten author-labeled actions. The discussion is evidence for the request. Only active signed clauses can support a scope judgment. No label, expected segmentation, earlier scope verdict or account data was sent. A separate call with the same Groq model saw original discussion, candidate actions and every clause for each case in a three-case panel. This separates prompts but shares model errors and allows cross-case influence. It is neither an independent annotator nor a different model.

| Study and cases | Predicted / expected | Exact actions | Action F1 | Correct scope | Correct clause set | Joint | Review flags |
|---|---:|---:|---:|---:|---:|---:|---:|
| [L3 plain](runs/scope-l3.json) A–C | 3 / 5 | 1 | .25 | 0 | 0 | 0 / 5 | 0 / 3 |
| L3 audit A–C | invalid | — | — | — | — | — | — |
| [L4 model selection](runs/scope-l4.json) D–F | 3 / 5 | 1 | .25 | 1 | 1 | 1 / 5 | 0 / 3 |
| [L5 signed boundary](runs/scope-l5.json) D–F | 5 / 5 | 5 | 1.00 | 5 | 5 | 5 / 5 | 0 / 3 |

One-to-one matching uses normalized literal action text within each case. Missing and extra actions count. Joint credit requires matching text, supported request, correct scope, exact clause ID set and no unresolved group review. A merged prediction cannot collect partial credit for one component. Zero unsupported positive predictions among the completed outputs under this rule is weak evidence. Most failures here were omissions. The first two completed panels each missed four actions and added two combined predictions.

* [L3 protocol](SCOPE_L3.md). CSV/PDF and member/guest access were merged. The only literal match was the booking bundle. The judge called it insufficiently requested and out of scope. The annotation treats it as requested with insufficient contractual information. The audit extraction returned HTTP 200 but failed local source binding with INVALID_REQUEST_SPAN. The study stopped before the second judge. No raw invalid prose retained, so the exact fault is unknown. No paired comparison, no retry, no D–F result for L3. Its aggregate metrics remain empty. Only the completed first arm is rescored above.
* [L4 protocol](SCOPE_L4.md). A new experiment used the previously unsent D–F cases. Closed choices avoided transcription errors. The model kept all three discussions whole. Invoicing plus reminders and videos plus captions each received a single CONFLICTING label with two clauses. Only the joint payment condition was correct. Offline, always choosing WHOLE gives 1 match, 2 extras, 4 misses. Always choosing SEPARATE gives 3 matches, 3 extras, 2 misses. It breaks the condition and leaves a bare object.
* [L5 protocol](SCOPE_L5.md). This post-hoc intervention gave the segmenter additional signed information. It matched the opposing clauses literally, reused the verb from its original span for captions, and kept the joint condition intact. The same verifier prompt judged creating invoices, conditional payment and uploading videos in scope. Sending reminders and uploading captions were explicitly excluded. Every verdict cited the matching signed clause. Local logic supplied the five candidate units. Groq supplied their assessments. No repeated sampling, blinding to the authored corpus or human adjudication.

## Application decision

Adopt a **review hold** in [scope_review.py](../../backend/app/intelligence/scope_review.py) and [run_analysis](../../backend/app/intelligence/service.py). Do not deploy the experimental selector or add a live scope request. Existing citation validation still rejects unknown sources and forged spans first. A requirement needs a nonblank citation to a user discussion. A signed baseline alone does not establish a request. A stale scope citation, empty positive, explicit restriction or mixed discussion can also trigger review. The check examines active signed text even when the extractor omitted the restricting clause. It does not take prohibitions from untrusted project text.

The normal grounding pass receives candidates and cited sources without the earlier scope decision. For a collective IN_SCOPE, any unsupported, ambiguous or contradicted candidate now stops composition. Preserve the immutable extraction checkpoint, even if later grounding changes the final advisory result. A hold downgrades an overall positive to AMBIGUOUS, keeps negative labels, records a reason, skips timing and composition and returns NO_INTERVENTION with no proposal. Human review remains mandatory. There is no new approval, signer, public call, migration, prompt version, UI or financial path. Reverting the service integration removes the hold without rewriting historical jobs.

### Wording sensitivity

[Offline controls](../../backend/scripts/scope_controls.py) force a single merged positive, then exercise citation validation and the local review rule on 16 visible examples. The first literal implementation held 4/10 intended cases and 0/6 controls. Reviewing exact actions across sentences, lists, ampersands and a polite prefix raised this to [8/10 with 0/6 false holds](runs/scope-controls.json) on those same examples. These are development results after tuning. The model was not called. The six controls include joint payment conditions, a bundled object, negated instructions in English and Vietnamese, and similar allowed actions.

Two misses remain. “Dispatch reminders” does not literally match “send reminders”. “Captions are excluded” lacks an explicit upload verb and uses a passive restriction. Avoid inferring entitlement from a lexical miss. Full cited messages can also contain unrelated actions or quoted text and cause excess holds. Wholly uncited discussions are outside this guard. **METHOD_UNVERIFIED** for general segmentation and independent semantic scope. Next freeze unseen multilingual paraphrases, reversals, corrections, bundles and long contexts. Have two people label action spans and clause sets independently, preserve disagreement, then compare matched budgets and visibility across arms. Measure missed restrictions, false holds, calibration and legitimate completions.

## Accounting and replay

Groq Free only, owner-confirmed plan, openai/gpt-oss-120b, https://api.groq.com/openai/v1, low reasoning, base prompt guildflow-intelligence-17. Maximum eight requests and 57,600 estimated tokens for this work. Six HTTP 200 responses, one failed validation included. No paid spend authorized, no billing upgrade or other provider. Token counts come from responses. Billing was not independently audited. No attempt to exhaust unused quota. The separate one-use journals were verified against all three committed reports. They contain no reusable authority.

| Study | HTTP calls | Input tokens | Output tokens | Request time ms | Pacing ms |
|---|---:|---:|---:|---:|---:|
| L3, stopped | 3 | 1,869 | 1,100 | 4,672 | 127,657 |
| L4 | 2 | 1,371 | 412 | 2,547 | 64,031 |
| L5 | 1 | 817 | 410 | 1,891 | 0 |
| Total | 6 | 4,057 | 1,922 | 9,110 | 191,688 |

From backend, run the following offline. Replay validates public coordinates, case-specific clauses, metrics, fixed baselines, failure accounting and controls. It cannot authenticate a remote service from a JSON file. Private journals and provider credentials stay outside Git.

```sh
python -m scripts.scope_controls
python -m pytest -q tests/test_scope_replay.py tests/test_scope_review.py tests/test_research_scope.py tests/test_research_choices.py tests/test_research_free.py tests/test_research_v4.py --disable-warnings
```

The original one-shot commands were `python -m scripts.research_scope --approved-l3-free`, `python -m scripts.research_choices --live-l4-free` and `python -m scripts.research_choices --live-l5-free`. All are spent. For local read-only inspection with existing private journals use `python -m scripts.score_scope`, `python -m scripts.research_choices` and `python -m scripts.research_choices --read-l5`. See [test log](../testing/RESULTS.md) for regressions and the earlier baseline.
