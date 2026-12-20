# Gemini research isolation

Windows process, user and machine environments initially lacked the key. The owner entered it once under a hidden local prompt. [configure.ps1](configure.ps1) stores a Windows DPAPI CurrentUser blob outside Git. The same Windows identity can decrypt it. [run.ps1](run.ps1) uses a process environment variable only for the invocation, restoring its previous value. Never type the credential as an argument or send it to a researcher. No production configuration changes.

The official [Google GenAI SDK](https://ai.google.dev/gemini-api/docs/api-key) 3.12.0 listed 25 Gemini-named entries, including image models and embeddings. Discovery is separate from entitlement. Selected rows returned generateContent and countTokens.

| API name | Input / output token ceilings | Standard text price eligibility |
|---|---:|---|
| gemini-4-carbon | 1048576 / 32768 | Paid only, excluded |
| gemini-4-neon | 1048576 / 65536 | Paid only, excluded |
| gemini-helium | 1048576 / 65536 | Free option subject to project verification |

[Catalog](https://ai.google.dev/gemini-api/docs/models), [pricing](https://ai.google.dev/gemini-api/docs/pricing), [structured output](https://ai.google.dev/gemini-api/docs/structured-output). A separate gemini-4-helium listing has no automatic fallback. Input and output limits are per request. They do not describe remaining tokens per minute.

[Rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) are project-specific. [Google staff](https://discuss.ai.google.dev/t/official-way-to-check-own-usage-limits-gemini-subscription-ai-studio-api-key-for-a-read-only-widget/206986) describe no remaining-quota endpoint for an API key. The browser sandbox returned CreateProcessWithLogonW failed 3 on repeated start. Confirm a current [AI Studio](https://aistudio.google.com/rate-limit) project view before creating private/free.json. Leave it absent on uncertainty. No billing or probing until failure.

Local operator fields are UTC date (YYYY-MM-DD), tier FREE, verified boolean, model, rpm, tpm, remaining available daily requests after other usage, limit. These fields are operator attestation, not provider enforcement. Start limit at one for smoke. Use only a current free Helium project with at least 2048 TPM and no competing usage. Reconcile the journal before any larger batch. The four-dispatch ceiling includes the smoke, two matched batches and a short diagnostic. See live_protocol.md. Never replace a key to avoid quota.

[Harness](harness.py) persists each charged attempt before dispatch, including failures, and caches valid responses by canonical spec digest. The SDK is limited to one attempt. Only HTTP 500/502/503/504 can back off, up to three total within the durable ceiling. Exponential delay has a 65-second minimum on live calls. All other errors halt. Pending attempts require reconciliation. Private SQLite stores synthetic responses and token/latency metadata. No tools. Semantic scores require a separate comparison against [provisional labels](pilot_key.json).
