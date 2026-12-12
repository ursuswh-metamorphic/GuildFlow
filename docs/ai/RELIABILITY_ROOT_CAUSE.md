# AI reliability diagnosis — 12 December 2026 ICT

Baseline: clean matching local/remote `54a018dd25eec6109d11854f119c0f9caf143a25`. The former hackathon deadline elapsed; no submission, extension or eligibility is assumed. Preserve all previous failed jobs and request ledgers. This report separates observed causes from hypotheses.

| Failure | Evidence-supported cause / uncertainty | Correction and regression |
|---|---|---|
| INVALID_SOURCE_SPAN | Model supplied offsets/quotes that did not exactly match the immutable source | Existing exact citation catalogue/materialization; forged references/Unicode/caller offsets fail closed |
| UNKNOWN_RELATION_REFERENCE | Actual output used a citation handle where a source ID was required | Existing separate source/citation namespaces and finite reference enums; known-reference policy remains independent |
| CONTEXT_LIMIT | Actual locally assembled request exceeded the configured resource bound | Stage projections retain signed/coordination text and full server graph; measured per call, no silent clipping |
| HTTP 400 | Actual schema diagnostic failed, but its exact server cause was not retained conclusively | Strict required/additionalProperties schema, pruned unreachable financial definitions and finite enums. Do not retroactively call it a proved schema-compiler defect |
| HTTP 413 | Actual project request was 22,358 serialized bytes. The worker retained status/usage metadata but not its error body or rate headers, so historical cause cannot be recovered from that job | New bounded error reader exports only allowlisted classifications/numeric limits, never provider prose/organization/credentials. Distinguish TPM request-cap failure from byte-size rejection only when the response supports it |
| Incorrect grounding | Actual out-of-scope request was treated as unsupported although it appeared in discussion | Existing source-only independent grounding excludes prior scope/relationship judgements; grounded request does not establish acceptance |
| Unnecessary intervention | Actual productive discussion received an unnecessary intervention | Dialogue-only timing preserves productive silence; signed constraints remain available for composition |
| Invented authority | Actual composition O4 proposed a binding steering committee, despite valid JSON/financial shape | Prompt restriction plus new conservative English narrative guard rejects introduced committees/binding overrides and model-certified participant consent before publication. Not a general semantic proof; multilingual/paraphrase failures and false rejections remain evaluation concerns |
| Full-project acceptance | All historical full jobs failed; component passes do not establish project/UI/human acceptance | One separately approved four-call follow-up, append-only checkpoint, no retry/actor/quota changes; actual outcome must be recorded separately |

## Current provider verification

Read existing private configuration without printing values: Groq `https://api.groq.com/openai/v1`, `openai/gpt-oss-120b`, low effort, 2,000 output cap, 65-second pacing. Existing separate four-slot journal had **zero reservations** before this continuation. Chrome's authenticated Personal organization displayed **Free — Current Plan ($0)** and GPT-OSS 120B limits **30 RPM / 1K RPD / 8K TPM / 200K TPD** on 12 December. No plan, permission, key or model was changed. This is an observed console account limit, not a public billing receipt or proof about other organizations.

Groq documents [organization-level rate limits and numeric headers](https://console.groq.com/docs/rate-limits), [HTTP errors](https://console.groq.com/docs/errors) and [strict structured-output models](https://console.groq.com/docs/structured-outputs). Its [120B model page](https://console.groq.com/docs/model/openai/gpt-oss-120b) lists a 131,072 context window. Model context capacity is separate from account rate capacity. A past 413 alone does not prove which limit applied. Limits may change; use observed headers for the specific request.

## Non-spending measurement and controls

[Offline current-project sizing](../testing/product-payload-preflight.json) uses authenticated context plus an explicitly hypothetical one-candidate mediation branch through MockTransport. Four mocked responses are **zero outbound model requests** and are not model acceptance. It measured three signed sources, 18 total sources, preserved context hash, and each system/user/schema/wire component. The actual model may return a different candidate set and produce larger downstream payloads.

Prompt 13 records exact serialized bytes and separate UTF-8 system/context/schema sizes, heuristic input tokens, completion budget, reported usage, latency and safe numeric HTTP diagnostics. Existing byte-unit input bound stays unchanged. Explicit QA operator bounds are **24 KiB serialized / 7,200 estimated input-plus-completion tokens**, a conservative margin below the observed 8K TPM. The estimate is `ceil(conservative UTF-8 input units / 3)`, not a tokenizer guarantee or a claimed provider byte limit. Oversized requests fail locally before authorization disclosure/request consumption; no automatic decomposition spends additional calls.

New targeted diagnostics/narrative plus existing citation/privacy/financial-schema checks: **25 passed**, one existing Starlette/httpx warning, 0.15s. First Ruff check found two long lines and an assigned lambda; formatting/def correction then passed. These targeted tests are not a new full regression or a live-model metric. New fields are trace metadata; financial manifests, ABI, chain rules and existing signatures are unchanged.
