# GuildFlow

> **V2 review branch · Shift book** · [Decision](docs/design/redesign-v2/07_WINNING_DESIGN.md) · [Before and after](docs/design/redesign-v2/screenshots/README.md) · [Verification](docs/design/redesign-v2/09_FINAL_QA_REPORT.md)
>
> The current frontend is under founder review. The Modern Guild screenshot and milestones below document the earlier implementation.

**Agree on changing work, verify contributions, and protect each contributor's payment.**

GuildFlow is an Aevum testnet collaboration MVP for independent software teams and their clients. It brings requirements, responsibilities, evidence and payment decisions into one reviewed workflow. It is not a production financial service; all demonstrated assets are test assets.

The protected Aevum payment flow is real: **three contracts, 26 confirmed public transactions, 2 tUSD8 funded = 1.6 paid + 0.4 refunded**, with zero outstanding balance. A complete actual Groq Free project analysis now succeeds and is visible in Modern Guild; human proposal/negotiation acceptance and broader product gates remain incomplete. [Actual AI trace](docs/ai/runs/product-project.json), [current status](docs/STATUS.md).

Owner-reviewed Option 1 is now an **OPEN unfunded advisory proposal, 0 votes**, with readable terms and explicit stale-data handling. A bounded local-only claim prototype completed one isolated Anvil payout; it has no public/model signing authority and retains a documented journal-retention gap. [Product completion report and remaining gates](docs/PRODUCT_COMPLETION_REPORT.md). Production hosting, public execution/publication and full multi-party/browser-wallet acceptance remain incomplete.

![Modern Guild authenticated workspace — scripted synthetic local demonstration](docs/design/release/lead-workspace-1440.png)

This screenshot uses actual local application records on Anvil, a synthetic MOCK token and scripted test participants. It is not a live LLM result, independent human consensus or a new Aevum transaction. The approved [Modern Guild visual system](DESIGN.md) uses original survey artwork, Barlow Condensed and DM Sans.

## The workflow

1. **Agree:** verified accounts bind wallets; a client, 2–5 contributors and a resolver review versioned manifests. All fixed parties sign financial commitments using EIP-712. Votes are advisory.
2. **Coordinate:** define tasks, exact allocations, acceptance criteria and deadlines. A funded milestone's terms and recipients stay immutable across later amendments.
3. **Record evidence:** collect an authorized GitHub PR through a read-only App, or upload inert text privately. Verify canonical hashes and independent scoped Merkle proofs. Recorded, source verified, accepted and paid are distinct states.
4. **Review change:** advisory intelligence extracts cited requests, independently checks grounding, compares signed scope, traverses stored impact paths and separates intervention timing from composition. Humans review/edit/reject/submit proposals through existing governance.
5. **Settle independently:** each contributor has a separate tranche with submission, acceptance, challenge, bounded dispute resolution and deterministic timeout. Fixed-recipient claims cannot pay twice.

## Run the reproducible Docker demo

Requires Git, Docker with Linux containers and Compose v2. It needs no owner database, wallet keystore, Groq key, OAuth credential or copied dependency folder. Published ports bind loopback only.

```sh
git clone --branch foundation/phase-0 https://github.com/ursuswh-metamorphic/GuildFlow.git
cd GuildFlow
docker compose -f compose.release.yaml up -d --build
docker compose -f compose.release.yaml --profile seed run --build --rm --no-deps seed
```

Open **http://localhost:3100**, sign in as `demo-lead@example.com` or `demo-client@example.com`, and retrieve the one-use code from **http://localhost:28026**. Select **Synthetic Docker protected settlement**. Allow several minutes for real local confirmations/challenge expiry. The seed demonstrates actual HTTP/SMTP/database/local-chain activation, evidence, funding, partial dispute and conservation; all participant decisions are explicitly scripted synthetic actions. AI defaults **off** and seed makes **zero model requests**.

The local chain is **31337 / MOCK**, separate from official **44005 / tUSD8**. Repeated completed seed returns the existing workspace. `docker compose -f compose.release.yaml down` preserves data. [Configuration, migrations, persistence, guarded reset and troubleshooting](docs/operations/REPRODUCIBLE_DOCKER_DEMO.md). Until owner-approved publication, access to the private GitHub repository is required.

## Architecture and security

Next.js/TypeScript forms and same-origin proxy connect to a modular-monolith FastAPI service. PostgreSQL stores private encrypted snapshots, immutable histories and durable jobs. A worker handles authenticated GitHub delivery processing, event backfill/indexing, canonical block checks and reorg recovery. OpenAPI types and contract ABIs are generated.

Owner-approved model context crosses a separate advisory boundary: strict structured outputs, exact citation handles, independent grounding, deterministic graph traversal, current-version/ACL rechecks, resource budgets and human proposal review. The model has **no wallet, shell, SQL or arbitrary HTTP tools**, and cannot accept evidence, cast votes, adjudicate disputes or release funds. Read-only claim recommendations derive from confirmed contract state. No autonomous executor is enabled.

[Editable architecture diagram](docs/architecture/guildflow-release.drawio) · [AI architecture](docs/ai/ARCHITECTURE.md) · [final agent security review](docs/security/FINAL_AGENT_SECURITY_REVIEW.md) · [financial specifications](docs/07_SMART_CONTRACT_SPEC.md) · [nonce-bound recovery](docs/testing/TRANSACTION_REPLACEMENT_RESULTS.md).

The research methods are inspired by [ReqLens](https://github.com/pld4kor-dot/ReqLens/tree/17630ea3150a86c1183346611564095254d5c346) and [ProMediate-Eval](https://github.com/microsoft/ProMediate-Eval/tree/6b4b857d1304a9f18ef100511d53f9694762f597). This is an independent bounded implementation, not a full reproduction or a claim of academic novelty. CaMeL/AgentDojo inform boundary/testing principles; no benchmark equivalence or immunity is claimed. [Pinned research mapping](docs/ai/UPSTREAM_RESEARCH_ANALYSIS.md), [third-party notices](NOTICE.md).

## Actual Aevum evidence

Solidity **0.8.30**, EVM **Paris**, OpenZeppelin **5.4.0**. Reuse existing deployments; do not rerun a deployment operator as setup.

| Contract / asset | Verified Aevum address |
|---|---|
| AgreementRegistry | [0x516d806ef09673c69ad2835a03ff4ef52d8a3735](https://explorer-test.qday.info/address/0x516d806ef09673c69ad2835a03ff4ef52d8a3735) |
| EvidenceRegistry | [0xd8785373b0176ba990e19f8b4e0e3d29e5b9a5a8](https://explorer-test.qday.info/address/0xd8785373b0176ba990e19f8b4e0e3d29e5b9a5a8) |
| MilestoneEscrow | [0x63a2adc3eda77d00e7839adfc5af8b52760ffb01](https://explorer-test.qday.info/address/0x63a2adc3eda77d00e7839adfc5af8b52760ffb01) |
| Official tUSD8, six decimals | [0x456569838f1d43009a91eba4263147afd7233483](https://explorer-test.qday.info/address/0x456569838f1d43009a91eba4263147afd7233483) |

[26 freshly checked canonical receipts, runtime/bindings and conservation](docs/testing/final-aevum-read.json) · [public payment walkthrough](docs/testing/AEVUM_LIVE_RESULTS.md) · [actual GitHub-source anchor transaction](https://explorer-test.qday.info/tx/0x910c8064af0763442c5cf681baefdadd4eb4bd0b6c00d415e4cf990ec822e969) · [independent Merkle verification](docs/testing/github-anchor-independent.json).

GitHub OAuth, numeric source identity, PR collection, anchor, redelivery/dedup and project revocation were verified. The project grant remains intentionally revoked; reauthorization is needed only for future imports. Hash/provenance does not prove authorship or work quality. No new public transaction is needed to inspect existing evidence.

## AI provider and measured results

Groq Free Plan, `openai/gpt-oss-120b`, explicit owner data-sharing/request allowance only. Keys stay in private local configuration outside Git; never paste credentials into issues/chat. [Setup](docs/ai/GROQ_SETUP.md), [bounded acceptance plan](docs/ai/LIVE_ACCEPTANCE_PLAN.md).

The latest continuation observed **9 requests**, including HTTP 400/413 failures. Corrected synthetic extraction/grounding and two timing decisions passed; one composition option invented authority and was rejected at semantic review. The actual project job failed HTTP 413; prompt-12 projection is tested offline and awaits its authorized follow-up. No complete B2 workflow, 18-case benchmark score or human negotiation success is claimed. [Measured evaluation and raw outputs](docs/ai/EVALUATION_RESULTS.md).

## Development and verification

Pinned tools: Node **22.14.0**, npm **10.9.2**, Python **3.12.2**, uv **0.13.7**, Foundry **1.7.1**. Dependencies are locked in `package-lock.json` and `backend/uv.lock`. On Windows use NTFS for host npm workspace links; Docker avoids this host-link requirement.

```sh
npm ci
uv sync --frozen --project backend
npm run test:contracts
npm test
npm run check:generated
npm run typecheck
npm run build
npm run test:design
npm audit --audit-level=moderate
cd backend
uv run --frozen ruff check .
uv run --frozen ruff format --check .
uv run --frozen pytest -q
```

For full integration set `GUILDFLOW_TEST_DATABASE_URL`, `GUILDFLOW_TEST_RPC_URL`, `GUILDFLOW_RUN_CHAIN_E2E=1` and SMTP/Mailpit ports as documented in [final verification](docs/testing/FINAL_RELEASE_VERIFICATION.md). Tests migrate isolated schemas; use a disposable Anvil, never reset the original history. Compile contracts before Node deployment-verifier tests. Generate OpenAPI/types/ABI together; see [artifact plan](docs/architecture/SHARED_ARTIFACTS.md).

Actual current local regression: **270 Python, 69 Node, 50 Solidity**, with fuzz/invariants and real local payment integration. Generated consistency, typecheck/build and audits passed. [Exact commands, CI, screenshots, failures and evidence limits](docs/testing/FINAL_RELEASE_VERIFICATION.md). These counts are software tests, not model-quality metrics.

## Release status and next steps

The testnet core and runnable local payment package are demonstrated. Thirty local and nine Aevum read-only authenticated responsive views pass automated accessibility/overflow checks. Complete real-project AI acceptance, human-reviewed proposal, extension-payment/operational checks and manual assistive-technology review remain separately tracked in [TC01–TC21](docs/testing/FINAL_P0_ACCEPTANCE.md). Priorities are reliability and review, not autonomous signing, a new graph database or additional chains.

Registration/team/track, source license, public repository approval, video access and final submission need owner confirmation. No public application hosting or hackathon submission has been performed. [Evidence index](docs/submission/EVIDENCE_INDEX.md) · [demo runbook](docs/operations/FINAL_DEMO_RUNBOOK.md) · [pitch](docs/submission/PITCH_CONTENT.md) · [video script](docs/submission/VIDEO_SCRIPT.md) · [submission checklist](docs/submission/FINAL_SUBMISSION_CHECKLIST.md) · [publication review](docs/security/PUBLICATION_REVIEW.md).
