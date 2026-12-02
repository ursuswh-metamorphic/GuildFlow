# AI Agent integration readiness — interface inventory

No LLM, orchestrator, autonomous signer, smart-account session, ERC-4337 or ERC-8004 is implemented by this checkpoint. This is a map of existing deterministic capabilities, not approval to let an Agent act.

Reasoning reads authorized context. Recommendation proposes untrusted structured data. Authorization belongs to the authenticated participant and, for financial terms, every fixed signer. Execution belongs to their wallet or a separately bounded executor. These stages must not collapse into a single tool call.

## Existing trust boundaries

All project reads must retain `project_access`; guild membership does not grant private project access. Cookie authentication alone does not authorize mutations: exact Origin, session-bound CSRF, rate limits and role checks remain mandatory. Do not pass browser cookies, raw OAuth tokens, signing keys or keystore access to an Agent. Add no internal bypass route.

Existing services: app.projects.access handles ACL; app.agreements.manifest computes JCS/terms/EIP-712; agreements.safety and funded adapters preserve signed obligations; work_items handles immutable draft revisions/advisory votes; evidence.service records/merklizes encrypted snapshots; integrations.collector performs source readback; settlement.service prepares immutable intents; settlement.chain and agreements.chain verify receipts/code/state; reconciliation.service maintains canonical projections/checkpoints.

P0 recovery adds settlement.broadcasts append-only hash/nonce observations and an explicit replacement readback route. It checks an already-public, same-sender/nonce/payload transaction; it grants no signing, fee or replacement authority. Original actor, fixed-party binding, CSRF, idempotency and canonical checks remain mandatory. A future Agent must not invent a hash or use recovery to retry with another nonce/payload. See ADR 0006.

Contract authority is unchanged: AgreementRegistry.activate requires all fixed-party signatures. EvidenceRegistry.anchor is scoped to contributor/project/milestone and does not release funds. MilestoneEscrow fund/submit/accept/openDispute/resolve retain their actors, bounded recipients and deadlines. `claim` and `applyTimeout` are permissionless on-chain but send only to fixed recipients under signed state/timers. Their API preparation remains authenticated/project-scoped. A future executor may prepare or relay these exact transitions only after deterministic policy and separate explicit authorization; permissionless does not mean unrestricted wallet access.

## Action protocol proposed for tomorrow, not implemented

Start with a read-only context assembler over existing DTOs. Carry project ID, agreement version/manifestHash, chain ID/deployment/code hashes, confirmed block/hash, provenance labels and explicit missing/stale data. Do not invent claimability from wall-clock UI state. Use verified chain reads.

If later approved, a recommendation envelope should contain kind, projectId, baseVersion, manifestHash, canonicalCheckpoint, referenced evidence IDs and proposed existing API payload. Validate with existing generated schemas, reject extra fields and revalidate current policy at preparation. Reuse expectedRevision and actor/action/idempotency-key binding; no silent retry with a new financial payload. Cache only tenant-scoped permitted data.

Draft creation is not financial authorization. Signed/funded terms and fixed recipients/amounts are immutable. Evidence analysis cannot promote uploads to SOURCE_VERIFIED, approve quality, select a dispute outcome or authorize payout. Preserve RECORDED/source-authenticated/accepted as separate facts.

Prompt-injection surfaces include PR bodies, task titles, agreement prose, uploaded files, dispute narratives and exports. Treat all as quoted data with source IDs. Do not allow their text to choose tools, recipients, credentials, privileges or instructions. Restrict context fields and length; secrets and raw snapshots are opt-in separately authorized data, never default Agent context.

Missing interfaces: no single least-privilege context DTO, no narrowly scoped Agent authorization principal, no recommendation approval record and no bounded executor policy exist. Propose these only after P0 gates close; do not build a generic arbitrary HTTP/SQL/wallet tool. Existing signed manifests, immutable intents and canonical receipt verifiers should be reused rather than replaced.

## Actual generated API inventory

Exact request/response schema names below come from committed OpenAPI. Nested definitions are in packages/shared/openapi.json and generated api.d.ts. READ operations still require project/session scope except public health; every mutation must retain its existing route actor/CSRF rules.

| Existing endpoint | Request schema | Success schema |
|---|---|---|
| GET `/api/v1/agreements/{candidate_id}/activation` | none | ActivationView |
| POST `/api/v1/agreements/{candidate_id}/confirm` | ConfirmationRequest | ConfirmationView |
| POST `/api/v1/agreements/{candidate_id}/signatures` | SignatureRequest | AgreementView |
| POST `/api/v1/auth/login-request` | LoginRequest | MessageResponse |
| POST `/api/v1/auth/login-verify` | LoginVerify | IdentityView |
| POST `/api/v1/auth/logout` | none | MessageResponse |
| POST `/api/v1/disputes/{dispute_id}/decision-draft` | DisputeDraft | DocumentView |
| GET `/api/v1/disputes/{dispute_id}/export` | none | none |
| POST `/api/v1/evidence/batches/{batch_id}/confirm` | ConfirmationRequest | BatchView |
| POST `/api/v1/evidence/verify` | ProofCheck | ProofResult |
| GET `/api/v1/evidence/{evidence_id}/proof` | none | BatchView |
| GET `/api/v1/evidence/{evidence_id}/snapshot` | none | none |
| GET `/api/v1/guilds` | none | Page_GuildView_ |
| POST `/api/v1/guilds` | GuildCreate | GuildView |
| POST `/api/v1/guilds/{guild_id}/invites` | InviteCreate | InviteView |
| GET `/api/v1/guilds/{guild_id}/members` | none | Page_MemberView_ |
| PATCH `/api/v1/guilds/{guild_id}/members/{user_id}` | GuildRoleUpdate | MemberView |
| POST `/api/v1/guilds/{guild_id}/projects` | ProjectCreate | ProjectView |
| GET `/api/v1/integrations/github/callback` | none | MessageResponse |
| POST `/api/v1/integrations/github/identity` | none | AuthorizationView |
| POST `/api/v1/invites/accept` | InviteAccept | MessageResponse |
| GET `/api/v1/me` | none | IdentityView |
| GET `/api/v1/projects` | none | Page_ProjectView_ |
| GET `/api/v1/projects/{project_id}` | none | ProjectView |
| GET `/api/v1/projects/{project_id}/agreements` | none | Page_AgreementView_ |
| POST `/api/v1/projects/{project_id}/agreements/freeze` | FreezeRequest | AgreementView |
| POST `/api/v1/projects/{project_id}/agreements/import` | AgreementImport | AgreementView |
| GET `/api/v1/projects/{project_id}/chain-events` | none | Page_EventView_ |
| GET `/api/v1/projects/{project_id}/disputes` | none | DisputePage |
| POST `/api/v1/projects/{project_id}/disputes/decision-draft` | DisputeDraft | DocumentView |
| GET `/api/v1/projects/{project_id}/disputes/documents` | none | Page_DocumentView_ |
| POST `/api/v1/projects/{project_id}/disputes/draft` | DisputeDraft | DocumentView |
| POST `/api/v1/projects/{project_id}/disputes/response-draft` | DisputeDraft | DocumentView |
| GET `/api/v1/projects/{project_id}/evidence` | none | EvidencePage |
| POST `/api/v1/projects/{project_id}/evidence/batches` | BatchCreate | BatchView |
| GET `/api/v1/projects/{project_id}/evidence/export` | none | none |
| POST `/api/v1/projects/{project_id}/evidence/import` | EvidenceImport | EvidenceView |
| POST `/api/v1/projects/{project_id}/evidence/upload` | Body_upload_api_v1_projects__project_id__evidence_upload_post | EvidenceView |
| GET `/api/v1/projects/{project_id}/integrations/github` | none | Page_GithubConnectionView_ |
| POST `/api/v1/projects/{project_id}/integrations/github/authorize` | GithubAuthorize | AuthorizationView |
| GET `/api/v1/projects/{project_id}/integrations/github/install` | none | InstallationView |
| DELETE `/api/v1/projects/{project_id}/integrations/github/{integration_id}` | none | MessageResponse |
| GET `/api/v1/projects/{project_id}/milestones` | none | Page_MilestoneView_ |
| POST `/api/v1/projects/{project_id}/milestones` | MilestoneCreate | MilestoneView |
| PUT `/api/v1/projects/{project_id}/parties` | PartiesUpdate | ProjectView |
| GET `/api/v1/projects/{project_id}/proposals` | none | Page_ProposalView_ |
| POST `/api/v1/projects/{project_id}/proposals` | ProposalCreate | ProposalView |
| GET `/api/v1/projects/{project_id}/settlement` | none | SettlementView |
| GET `/api/v1/projects/{project_id}/sync` | none | SyncView |
| GET `/api/v1/projects/{project_id}/tasks` | none | Page_TaskView_ |
| POST `/api/v1/projects/{project_id}/tasks` | TaskCreate | TaskView |
| POST `/api/v1/projects/{project_id}/tx-intents` | IntentCreate | IntentView |
| GET `/api/v1/proposals/{proposal_id}` | none | ProposalView |
| POST `/api/v1/proposals/{proposal_id}/votes` | VoteInput | ProposalView |
| GET `/api/v1/tasks/{task_id}` | none | TaskView |
| PATCH `/api/v1/tasks/{task_id}` | TaskUpdate | TaskView |
| GET `/api/v1/tx-intents/{intent_id}` | none | IntentView |
| POST `/api/v1/tx-intents/{intent_id}/broadcast` | ConfirmationRequest | IntentView |
| POST `/api/v1/tx-intents/{intent_id}/replacement` | ConfirmationRequest | IntentView |
| POST `/api/v1/wallets/challenge` | WalletChallengeRequest | WalletChallengeView |
| POST `/api/v1/wallets/verify` | WalletVerify | WalletView |
| DELETE `/api/v1/wallets/{wallet_id}` | none | MessageResponse |
| POST `/api/v1/webhooks/github` | none | MessageResponse |
| GET `/health/live` | none | Liveness |
| GET `/health/ready` | none | Readiness |
