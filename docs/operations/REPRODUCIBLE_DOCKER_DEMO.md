# Isolated runnable Docker demonstration

This package contains no owner database, environment file, API key, OAuth credential or wallet keystore. It builds locked application dependencies and deploys only local Anvil contracts on **31337**. It is a scripted synthetic demonstration, not public Aevum evidence, real participant consent or live LLM acceptance. Actual Aevum addresses/receipts remain separately committed under `deployments/aevum` and `docs/testing/final-aevum-read.json`.

## Clean checkout

Prerequisites: Git, Docker Engine/Desktop with Linux containers, current Docker Compose v2, network access for pinned images/npm/uv/Solidity compiler downloads, and free loopback ports **3100, 8100, 8548, 28026**. The Docker path does not require host Node/Python or copying installed dependencies. On Windows use an NTFS checkout for optional host tooling; Docker builds also work with source on exFAT.

```sh
git clone --branch foundation/phase-0 https://github.com/ursuswh-metamorphic/GuildFlow.git
cd GuildFlow
docker compose -f compose.release.yaml up -d --build
docker compose -f compose.release.yaml --profile seed run --build --rm --no-deps seed
docker compose -f compose.release.yaml ps
```

Until owner-approved publication, GitHub access to this private repository is required. Pin the reviewed implementation SHA before recording or distributing a release.

Open **http://localhost:3100**. Sign in as `demo-lead@example.com` or `demo-client@example.com`; retrieve the current one-use sign-in code at **http://localhost:28026**. Other scripted test identities: `demo-contributor-2@example.com`, `demo-contributor-3@example.com`, `demo-resolver@example.com`. Never treat possession of this deliberately public local inbox as hosted authentication security.

Select **Synthetic Docker protected settlement**. Inspect one active version with five actual local EIP-712 signatures, three tasks, three inert encrypted uploads (RECORDED, not GitHub SOURCE_VERIFIED), scoped anchors/submissions, two accepted tranches and one partial dispute/resolver award. Scripted local final conservation is **2 MOCK = 1.6 paid + 0.4 refunded**, no outstanding claim. The interface labels this local 31337 token **MOCK**, with six-decimal amounts. Official tUSD8 labels require the matching configured Aevum chain/token. AI remains unavailable until the operator supplies a separately authorized provider configuration. No actual model response is invented by the seed.

The seed uses only Anvil's deliberately unlocked disposable accounts through its local Docker network. It neither generates/imports owner wallets nor exports keys. It waits for actual local block confirmations and challenge expiry, rather than fast-forwarding beyond the API's RPC-freshness limit; allow several minutes. Synthetic script signatures, decisions and dispute statements are not human negotiation acceptance. Do not reuse these identities or public demo credentials on a public network.

## Configuration and persistence

[Compose](../../compose.release.yaml) is self-contained and overrides no original foundation service. [Environment reference](../../infrastructure/release.env.example) documents the fixed local defaults. Database is internal only; published ports bind loopback. API `/health/ready` verifies DB, fresh worker and expected RPC. Migrations run before API/worker. Contract code/bindings are rechecked on restart; mismatched/missing state stops initialization rather than redeploying silently.

Named volumes are `guildflow-release-demo_database`, `guildflow-release-demo_chain`, `guildflow-release-demo_configuration`. Configuration contains public deployment metadata, a newly generated private evidence-encryption key and scripted demo result metadata. The evidence key is generated once, owned by application uid 10001 with mode 0600, never embedded in an image or printed. Back up DB and that key together if retaining this synthetic workspace; do not rotate it by replacing the only copy.

Stop while preserving all data:

```sh
docker compose -f compose.release.yaml down
```

Restart with `up -d`. A completed seed returns the existing demo ID without creating another project. An interrupted seed leaves a marker and refuses automatic duplication. Inspect the actual error/readback first. To intentionally discard **only this synthetic release workspace** on the verified Windows development host:

```powershell
powershell.exe -NoProfile -File scripts/reset-release-demo.ps1 -ConfirmDiscardSyntheticReleaseOnly
```

The helper verifies exact Compose volume labels and Anvil 31337 on port 8548 before removal. It never targets `guildflow-foundation` volumes. On other systems inspect those same exact labels and configuration before any volume removal; do not delete owner data or the original Anvil.

## Provider and Aevum setup

Optional [AI overlay](../../compose.release-ai.yaml) supplies the current bounded Groq settings to API and worker. Put only `GUILDFLOW_AI_API_KEY` in an external, access-restricted env file using [the reference](../../infrastructure/release-ai.env.example). Set `GUILDFLOW_RELEASE_AI_ENV` to its absolute path. Run Compose with both `-f compose.release.yaml -f compose.release-ai.yaml`; the overlay still defaults to **AI disabled**. Set `GUILDFLOW_RELEASE_AI_ENABLE=true` only after checking the actual account remains Free and authorizing disclosure of the selected workspace. Existing per-job consent, four-request bound and daily job limit remain enforced. Do not use `docker compose config` without `--quiet` with real credentials; rendered output can expose environment secrets.

This configuration is preparation, not an additional clean-checkout live-model result. The actual successful named Aevum project analysis used the existing QA stack, not a newly seeded release workspace. No owner key/env is baked into Docker, no wallet tool is added and the overlay exposes no new ports. Stop the provider by removing the enable variable and recreating API/worker; queued jobs then fail closed rather than spending unexpectedly.

Default provider state is disabled, including in clean clones. Follow [Groq setup](../ai/GROQ_SETUP.md), keeping credentials outside Git and obtaining appropriate project-data/Free Plan authorization. This package does not silently inherit the owner's private configuration or spend a request. The existing owner-specific four-request follow-up is for the named Aevum project only; it is not permission to call the model for newly seeded data.

For actual Aevum, reuse verified public metadata and [deployment operations](AEVUM_DEPLOYMENT.md), not the local seed or unlocked Anvil accounts. The local seed and entrypoint refuse public chains. The existing main environment preserves signed historical records and the revoked GitHub project grant. Register/configure a separate exact origin, secure SMTP, persistent PostgreSQL/worker and approved GitHub installation before any hosted deployment. No public hosting is included here.

## Troubleshooting and evidence

- Startup not ready: `docker compose -f compose.release.yaml ps` and service logs; never print configuration/env/keys. Check ports and Docker memory/disk.
- Compiler TLS failure: release-tools installs OS CA certificates; do not disable certificate verification.
- Missing upload idempotency: corrected seed generates the required header; API rejection was a script defect, not grounds to weaken validation.
- Partial seed: preserve evidence of failure, inspect marker and isolated state, then intentionally reset only synthetic release volumes. Seed shares the API image and `run --build` explicitly refreshes it; do not accidentally reuse an older profile-only seed image after updating Git.
- AI HTTP 413/quota: retain failed jobs, reduce context offline, do not retry/upgrade or change actors to evade limits.
- GitHub installation absent: local uploaded evidence stays RECORDED; never promote it to SOURCE_VERIFIED.

Current results, initial failures and remaining gates are in [final verification](../testing/FINAL_RELEASE_VERIFICATION.md). A successful image build alone is not functional acceptance.

## Independent remaining-engineering release verification

Clean remote checkout505179a, new project guildflow-remaining-clean, API/web/tools/Anvil frozen builds, migration0015,17 actual local transactions passed.2MOCK=1.6paid+.4refunded; five-service restart preserved3 snapshot hashes/independent Merkle anchors and17 canonical receipts.24 actual authenticated clean-stack Chrome captures plus6 actual service-outage/recovery captures pass responsive/axe checks. Owner env/data/wallets never copied; provider off, no public transactions. [Machine-readable recovery](../testing/remaining-clean-recovery.json), [complete report](../REMAINING_ENGINEERING_COMPLETION.md).

For this recorded drill, the tracked remaining-QA override was copied outside the clone and only loopback ports/origin3102→3112,8102→8112,8551→8561,28027→28037 and image suffix qa→clean were changed. Build context was the unmodified remote clone, new project/volumes, --env-file .env.example. Commands: `docker compose --env-file .env.example -p guildflow-remaining-clean -f compose.release.yaml -f <external-override> build api web init-chain anvil`, `up -d --no-build --wait`, then `--profile seed run --rm --no-deps seed`. The new origin is read from configuration by the seed. Re-running seed after success reads the same stored result; it does not create new obligations.
