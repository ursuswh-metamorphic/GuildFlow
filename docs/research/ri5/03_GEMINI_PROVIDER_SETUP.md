# Gemini research isolation

Windows process, user and machine environments initially lacked the key. The owner entered it once under a hidden local prompt. [configure.ps1](configure.ps1) stores a Windows DPAPI CurrentUser blob outside Git. The same Windows identity can decrypt it. [run.ps1](run.ps1) uses a process environment variable only for the invocation, restoring its previous value. Never type the credential as an argument or send it to a researcher. No production configuration changes.

The official [Google GenAI SDK](https://ai.google.dev/gemini-api/docs/api-key) 3.12.0 listed 25 Gemini-named entries, including image models and embeddings. Discovery is separate from entitlement. Selected rows returned generateContent and countTokens.

| API name | Input / output token ceilings | Standard text price eligibility |
|---|---:|---|
| gemini-4-carbon | 1048576 / 32768 | Paid only, excluded |
| gemini-4-neon | 1048576 / 65536 | Paid only, excluded |
| gemini-helium | 1048576 / 65536 | Free option subject to project verification |

[Catalog](https://ai.google.dev/gemini-api/docs/models), [pricing](https://ai.google.dev/gemini-api/docs/pricing), [structured output](https://ai.google.dev/gemini-api/docs/structured-output). A separate gemini-4-helium listing has no automatic fallback. Input and output limits are per request. They do not describe remaining tokens per minute.

[Rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) are project-specific. [Google staff](https://discuss.ai.google.dev/t/official-way-to-check-own-usage-limits-gemini-subscription-ai-studio-api-key-for-a-read-only-widget/206986) describe no remaining-quota endpoint for an API key. The owner confirmed the Free Tier of the project used by the stored credential and authorized this free-only run. The browser sandbox failed before reading project counters. Available RPM, TPM and RPD remain unknown. No Hydrogen quota or promotional credit was attributed to Helium. No billing change, account upgrade, prepayment or key rotation.

The private operator file is a local authorization record. UTC date, verified FREE attestation and exact model are required. The previous draft conflated estimates with measured quota. Fields local_rpm=1, local_dispatch_cap=4 and local_size_guard=2304 describe application limits only. The size check adds serialized UTF-8 bytes to the requested output token ceiling (1024). This conservative heuristic is not tokenization. Before dispatching the batches, the local guard was adjusted from 2048 to 2304 to fit the frozen 2262-unit case. Model output budget and prompts did not change. Stop on any quota, auth or billing error. Cached smoke success is mandatory before the rest. No fallback.

[Harness](harness.py) persists each charged attempt before dispatch, including failures, and caches valid responses by canonical spec digest. The SDK is limited to one attempt. Only HTTP 500/502/503/504 can back off, up to three total within the durable ceiling. Exponential delay has a 65-second minimum on live calls. All other errors halt. Pending attempts require reconciliation. Private SQLite stores synthetic responses and token/latency metadata. No tools. Semantic scores require a separate comparison against [provisional labels](pilot_key.json).
