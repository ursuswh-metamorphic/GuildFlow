# Hosted testnet deployment preparation

## Product checkpoint — 12 December 2026

The former submission deadline elapsed; current work targets reliability/private-beta preparation, not assumed submission eligibility. [Product gates](../PRODUCT_COMPLETION_REPORT.md) include actual full-project AI and an owner-reviewed OPEN unfunded proposal. This is still a testnet MVP, not production financial-service acceptance.

An independent clean application checkout builds frozen backend/web images; [exact metadata](../testing/product-clean-checkout.json). The retained QA stack starts the final API/worker/frontend, reads preserved data, shows the real stored model output and reports readiness with AI paused. It is not a fresh-checkout reexecution of private model inference or hosted acceptance. [Optional AI overlay](../../compose.release-ai.yaml) reads credentials externally and defaults disabled. Keep production signing absent; the claim executor is an explicitly authorized isolated-local CLI only.

Before hosting: approve exact HTTPS hostname/ingress, DB TLS/persistence, SMTP and callback origins; keep DB/Mailpit/admin endpoints private; use persistent supervised indexing/AI workers, bounded requests/rate limits, monitoring/alerting and synchronized clocks. Back up PostgreSQL **and** evidence encryption/key custody with authenticated encryption, separate off-host retention and a tested isolated restore. Record restore integrity, access checks, recovery point/time and key recovery; a restart or local copy is not that drill. Authorization journals also require private persistent storage outside OS/test TEMP; a removed trial journal is retired, never reconstructed to authorize resend.

Existing-capacity Docker hosting is the lowest-complexity topology if the owner approves/operates it; managed app/DB/worker options below require fresh plan/cost/retention checks before purchase. No infrastructure, domain, SMTP account, encrypted off-host destination or paid model tier was provisioned. [Private-beta onboarding and feedback](PRIVATE_BETA_ONBOARDING.md) is preparation only, not market validation.

This is not mainnet or production financial-service acceptance. No public application, domain purchase or provider provisioning is authorized or performed. Current local Aevum deployments/history remain unchanged. A runnable localhost Docker package is the fallback.

Use compose.yaml plus compose.hosted.yaml only after owner approves the hostname/provider. The override requires explicit HTTPS application origin, HTTPS GitHub callback and hosted SMTP configuration. It disables insecure cookies, enables SMTP STARTTLS and persistent service restart. Existing Settings rejects non-HTTPS hosted origins and insecure hosted cookies. Ports remain loopback; the override does not expose databases, Mailpit, administrative services or signing.

TLS ingress must enforce certificate validation, 256 KiB request limits, read/idle timeouts, exact Host, secure forwarded headers and rate limits. Configure the server-only API origin on the private network; browser traffic uses the same-origin proxy. Do not trust arbitrary forwarded identity headers. Managed secrets must supply database credentials, evidence encryption key, App credentials and SMTP password. No wallet signing keys enter services or CI. The existing local_only PostgreSQL password is unsuitable for hosted use: use a private managed database with rotated unique credentials and verified TLS before approval.

Restore the actual public identity using deployments/aevum/runtime.public.env.example; verify receipts/runtime/bindings before enabling financial preparation. Never deploy new contracts just to start the app or repoint frozen projects. Local tests use separate random database schemas and Anvil.

Migration procedure: back up DB and encrypted payloads, retain the matching encryption-key version outside backups, run one migrate job with the release image, verify alembic head, start API/worker, check /health/live and /health/ready and verify deployment identity through actual scoped reads. Readiness is not financial finality. Do not run competing migration jobs. Roll back application images only if schema compatible; financial history is append-only. Validate a restore in a separate private database before a release.

Monitoring: readiness/worker age, chain synchronization lag/status/reorg count, RPC errors, webhook retry/FAILED counts and immutable transaction status. Redact cookies, OAuth codes/state/token headers, passwords, bodies and source snapshots. Uvicorn access logs are disabled to avoid callback-query credential logging. Add structured event IDs and correlation IDs only after redaction tests.

Backups/rotation/retention remain operational gates: define encrypted scheduled backups, off-host retention, restore drills and key custodians. Rotate GitHub/SMTP credentials through secret storage and revoke old credentials. Evidence AES-GCM key rotation requires versioned decrypt/re-encrypt migration preserving canonical hashes; do not replace the sole key and strand snapshots. Keep raw deletion/dispute-hold policy separate from immutable on-chain commitments. RPO/RTO and retention durations need owner policy; none is silently invented here.

Actual local restore drill passed into an isolated disposable PostgreSQL database, matching migration 0007 and critical table counts; the live database was unchanged. This does not verify encrypted off-host backups. See testing/final-p0-local-restore.json. Hosted Compose rendered successfully with synthetic required values; missing required values fail closed. Rendering does not verify credentials or start services.

Provider assessment: Render's free database expires after 30 days and free web services block outbound SMTP ports 25/465/587; these constraints conflict with durable data and the current SMTP configuration. Continuous indexing needs a persistent worker, not request-only execution. A paid managed service or owner-managed Docker host requires budget/hostname approval. Fly volumes are not automatically replicated, so volumes alone are not a backup plan. Sources: [Render free limitations](https://render.com/docs/free), [Render workers](https://render.com/docs/background-workers), [Fly volume durability](https://fly.io/docs/volumes/overview/). No provider was provisioned, priced or purchased.

Unverified: approved hosting provider, actual TLS ingress, managed DB, SMTP delivery, off-host restore drill, fresh-clone hosted smoke and load tests. Do not label this template deployed or production-ready. Owner configuration is required before public exposure.

## Release decision — 10 December 2026

The independently cloned [isolated Docker package](REPRODUCIBLE_DOCKER_DEMO.md) now passes migrations, API/worker/web/SMTP health, complete scripted local settlement, restart and three snapshot/proof checks. It binds loopback, labels Anvil/MOCK and disables AI; it is the verified runnable alternative, not hosted deployment or live-model acceptance.

| Option | Practical fit / verified limit | Decision |
|---|---|---|
| Existing owner-managed Docker host | Can retain PostgreSQL, continuous worker and matching encryption-key storage with the current topology. No approved host/HTTPS/SMTP/backup policy has been supplied | Prefer existing approved capacity if owner provides it; otherwise use verified local package |
| Render Free | Web sleeps after 15 idle minutes; free DB expires after 30 days; free web outbound SMTP ports are blocked. Free selection excludes other service types, including the current continuous worker. [Official limits](https://render.com/docs/free) | Unsuitable as an unchanged durable end-to-end free deployment |
| Vercel Hobby frontend plus separate backend/data | Potential Next.js hosting; current plan documentation includes backend features, but this particular FastAPI/PostgreSQL/worker/encrypted-evidence topology has not been ported or verified there. [Official plan](https://vercel.com/docs/plans/hobby) | Splitting platforms adds origin/OAuth/secrets/SMTP coordination; defer before deadline |
| Supabase Free PostgreSQL plus separate app/worker | 500 MB database; pauses after one inactive week. Does not itself establish compatibility of the complete existing application or supply its SMTP/worker configuration. [Official pricing](https://supabase.com/pricing) | Possible managed data component, not a verified whole-product deployment |

Any public path still needs exact HTTPS origin/callback, verified SMTP, private DB TLS, persistent encrypted storage/key custody, continuous indexing and backups. No service was provisioned, purchased or exposed, and no provider pricing guarantee is inferred from a Free label.
