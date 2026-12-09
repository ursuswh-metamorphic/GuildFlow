# Groq operator setup

Owner selected Groq on 9 December 2026. Official [structured-output documentation](https://console.groq.com/docs/structured-outputs) lists `openai/gpt-oss-120b` as supporting strict JSON Schema. The provider endpoint is **Groq**, `https://api.groq.com/openai/v1`; the `openai/` model-name prefix does not send requests to OpenAI. [Groq's API reference](https://console.groq.com/docs/api-reference) documents `max_completion_tokens`; [reasoning options](https://console.groq.com/docs/reasoning) support low effort for GPT-OSS.

**Current authorization:** Free Plan only, no upgrade/payment; owner confirmed the key's organization is Free Plan and explicitly approved the named test-project payload/destination. The reallocated 7 project + 4 synthetic requests have all been consumed. Local QA provider execution is paused; do not rerun the commands below on that exhausted allowance. [Actual failures, corrective code and last diagnostic](../testing/GROQ_LIVE_RESULTS.md). No complete project pipeline or B0/B1/B2 benchmark passed. Credentials remain ACL-protected outside Git.

1. Create/retrieve a key in the [Groq console](https://console.groq.com/keys). Account authentication and credential generation belong to the owner. Do not paste the key into chat.
2. Win+R → `powershell.exe -NoProfile -NoExit -File "G:\GuildFlow\scripts\configure-groq.ps1"`. Enter only the Groq key at the hidden prompt. This validates NTFS/protected ACLs, writes `%LOCALAPPDATA%\GuildFlow\ai\groq.env`, preserves an existing file and makes no API or blockchain request. It never requests wallet keys.
3. Confirm free-quota-only operation or the approved small spending ceiling before the engineering agent activates the provider. No paid plan or billing change is performed automatically.

The script selects GPT-OSS 120B, low reasoning effort, 2,000 completion tokens, conservative 24,000 input text-token units, four jobs per user/day and a 65-second interval. The [published free rate limits](https://console.groq.com/docs/rate-limits) are account/model-specific and can change; this pacing does not guarantee availability or prevent a request larger than the account TPM limit from failing. A 429 remains a visible redacted failure with safe numeric retry metadata, without automatic retries or a paid fallback.

The application keeps one advisory lane while heartbeat/indexing continue. A nine-minute job lease accommodates bounded paced calls. Session/ACL/context are checked again after pacing immediately before disclosure. Configuration changes invalidate queued calls; cached results are isolated by project/issue/context, model, prompt version and provider identity.

Non-spending preflight: `node docs/testing/phase4-context-preflight.cjs` reads an existing synthetic issue through authenticated local services and prints only context/hash/size metadata. The latest extract-stage check passed 16,706 conservative units against 24,000. This does not guarantee later payloads, account TPM availability or successful model reasoning. It never creates an analysis job or calls the provider.

To activate for local QA, append the private env file **last** to the existing compose env-file list and recreate only `api-ai-qa` and `worker` with `--no-deps`; the images must already contain the current code. Do not print `docker inspect` environment arrays or `compose config` with resolved credentials. Production AI remains opt-in; posting can enqueue analysis only after an authenticated user enables explicit text sharing and analysis-after-posts.

The small comparison command is prepared, not proof that it has run:

After explicit owner quota/spend authorization, the application smoke operator is `node docs/testing/phase4-live-ai-smoke.cjs --owner-authorized-groq-smoke` from the repository root. It resumes a private checkpoint, requests at most four completions and preserves financial state. It never submits a proposal or vote. Do not restart with a new checkpoint to bypass a failed job or consume extra requests.

```powershell
python -m scripts.evaluate_intelligence --config "$env:LOCALAPPDATA\GuildFlow\ai\groq.env" --case-id out-of-scope --max-requests 7 --authorize-api-spend --output ..\docs\ai\runs\groq-scope.json
```

Run from `backend` using the locked Python environment. This operator uses one **synthetic** textual case for B0 direct, B1 gated graph, and B2 mediation. It never reads private DB snapshots, signs or executes. Run it sequentially after the application smoke to share the owner's total request allowance; process-local pacing does not coordinate separate processes. Record failures as failures. A one-case comparison is not extraction F1, human satisfaction or a complete benchmark.
