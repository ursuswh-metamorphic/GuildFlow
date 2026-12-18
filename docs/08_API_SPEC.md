# 08 — API specification

## Product reliability additions — 12 December 2026

- Metadata assessments: `POST /api/v1/projects/{id}/intelligence/assessments/preview` accepts one current obligation and up to eight unique immutable evidence IDs, verifies private integrity locally, and returns an exact disclosure/hash with destination/model. It sends no provider request. Only the signed criterion and recorded summary/source/hash metadata are eligible; raw snapshots, diffs and functional reports are excluded.
- `POST .../assessments` requires Origin/CSRF, UUID Idempotency-Key, the unchanged preview hash and explicit `shareReviewedMetadata: true`. It queues one bounded call; list via `GET .../assessments`. Jobs share the existing per-user daily analysis budget; cancellations/failures retain their slots. `POST .../assessments/{assessmentId}/cancel` is requester-only and only cancels before RUNNING. A started disclosure cannot be recalled. Project/session/version/provider are rechecked after pacing and after generation; terminal observations/consent are immutable. Results expose CURRENT/STALE/UNAVAILABLE/INCOMPLETE without rewriting history. No automatic retry or financial action.
- `GET /api/v1/intelligence/analyses/{id}/freshness`: project ACL before RPC; CURRENT/STALE/UNAVAILABLE/INCOMPLETE plus `actionable`. Computes the same full context fingerprint used by protected action routes, excluding the job's own option responses. Proposal/task/preference changes can stale advice without changing version/discussion sequence. Readback does not alter a terminal job, call a model or authorize execution; action routes independently recheck current state.
- `GET /api/v1/projects/{id}/intelligence/evidence-matrix`: authenticated active-version criterion/evidence mapping; independent source authentication, local integrity, semantic, functional and human-acceptance fields. Default semantic/functional state is NOT_ASSESSED. No raw snapshot disclosure or automatic model call.
- Analysis views expose typed `stageResults` from additive migration 0010. Validated observations append and cannot overwrite; incomplete jobs cannot supply preference/proposal actions. Generated OpenAPI/types are updated with the source.
- The separately approved isolated-local executor is an operator CLI/library, **not an API/model tool**. Existing HTTP financial prepare/confirm contracts and signature requirements are unchanged. Its local authorization does not grant public execution.

## Phase 4 advisory intelligence contract — 9 December 2026

The owner authorized bounded advisory intelligence after P0. All new routes retain authenticated project ACLs; mutations retain Origin, CSRF and rate limits. Generated OpenAPI/TypeScript specify exact payloads.

| Route under `/api/v1` | Meaning |
|---|---|
| GET project `/intelligence` | Bounded discussion, issues, explicit preferences, analysis job results/errors and provider availability |
| GET project `/intelligence/context?issueId=...` | Authorized source preview and fingerprint; no private evidence bytes, credentials or signatures |
| POST project `/intelligence/issues`, `/intelligence/discussion` | Authenticated actor, issue/project binding, base version and expected event sequence; append-only discussion |
| POST project `/intelligence/analyses` | UUID Idempotency-Key, sequence/base version and explicit text-sharing consent; durable QUEUED/RUNNING/SUCCEEDED/FAILED/STALE states; disabled provider 503, budget 429, stale input 409 |
| POST `/intelligence/analyses/{id}/preferences` | Per-option explicit preference/approval/disagreement/withdrawal; silence unresolved, no governance or financial authority |
| POST `/intelligence/analyses/{id}/reviews` | Reviewed SAVE/REJECT/SUBMIT, context hash and optional edited ProposalCreate; SUBMIT reuses existing proposal role/version/funded-state checks |
| GET project `/intelligence/claim-recommendations` | Deterministic confirmed-state fixed-recipient eligibility only; no model tool, calldata, intent, signing or execution |

Model financial milestone/removal drafts and funded shared-prose rewrites are rejected. Humans author prospective financial terms through existing milestone APIs. Duplicate project/issue analysis snapshots are reused; invalid generation never becomes an empty successful answer. Semantic private-evidence scoring and autonomous settlement remain deferred. Earlier P1-deferral statements in this baseline are superseded only for this explicitly authorized advisory slice.
REST JSON `/api/v1`; OpenAPI generated from Pydantic, generate TS client; no hand-maintained duplicate types. Cookie session HttpOnly Secure SameSite=Lax (local dev explicit), CSRF for mutations, strict CORS. Every endpoint project ACL, role and version checks. Cursor pagination `{items,nextCursor}`. Amounts/timestamps decimal strings where protocol requires; UTC ISO timestamps for display. bytes32/address validated; structured errors `{code,message,details?,requestId}`; status 400 invalid, 401 unauthenticated, 403 unauthorized, 404 inaccessible/not found, 409 conflict/stale, 422 semantic, 429 limit, 503 RPC unavailable. Idempotency-Key for mutations involving tx intents/uploads; repeat same payload returns same response, conflicting payload 409.

| Method + path | Request → response / permission |
|---|---|
| POST /auth/login-request | email → generic 202; rate limit; SMTP delivery, no login bypass |
| POST /auth/login-verify | one-time token → session/user; never expose token in logs |
| GET /me | session → profile + wallets |
| POST /auth/logout | session + CSRF → revoke current session and clear cookie |
| POST /wallets/challenge | chainId,address → expiring domain-bound nonce/message |
| POST /wallets/verify | challengeId,message,signature → verified binding; validate stored message, domain, URI, chain, nonce, session, expiry, signer and EOA code; consume nonce |
| DELETE /wallets/{id} | own binding + CSRF → revoke; does not change frozen financial parties |
| POST /guilds | name → guild; authenticated |
| GET /guilds | → accessible guilds |
| GET /guilds/{g}/members | → cursor-paginated members; guild member |
| PATCH /guilds/{g}/members/{user} | role admin/member → member; administrator, retain last admin |
| POST /guilds/{g}/invites | email,role,projectId? → invitation; authorized admin/lead |
| POST /invites/accept | token,walletAddress? → membership; verified email binding, wallet required for project party |
| POST /guilds/{g}/projects | name,chainId,leadWalletAddress → draft project; guild member and verified wallet |
| GET /projects | → cursor-paginated projects accessible to caller, including explicit external project invitees |
| GET /projects/{p} | → project, roles, confirmed activeVersion; financialSummary is null until settlement exists |
| PUT /projects/{p}/parties | parties[{userId,walletAddress,role}] → draft parties; lead, no active agreement or unexpired live candidate |
| GET /projects/{p}/agreements | → cursor-paginated immutable candidate history |
| POST /projects/{p}/agreements/freeze | baseVersion,manifest → fresh candidate UUID, canonical manifest, typedData, digest and terms proofs; lead |
| POST /agreements/{a}/signatures | signature,signer → collected signatures; own bound snapshot wallet, duplicate signer idempotent |
| GET /agreements/{a}/activation | → unsigned transaction request after complete signatures and successful simulation; participant |
| POST /agreements/{a}/confirm | txHash → pending/confirmed; participant, independently verified receipt/event/state |

The routes above are implemented in the first backend slice. Generated OpenAPI is authoritative for exact input/response fields. All mutations require the exact Origin; authenticated mutations additionally require X-CSRF-Token from GET /me or login verification. No token, invitation code, raw wallet challenge or session secret is returned in logs/errors. Login/invite codes arrive only through configured SMTP (local Mailpit for development).

Guild admin/member roles manage the workspace, not financial authority. Guild membership alone grants no private project access. Project lead is the draft coordinator and a contributor; client/contributor/resolver are explicit, separate project roles. Inaccessible resources return generic 404. A project invitation alone does not join the invitee to the guild.

Agreement freeze consumes the complete validated manifest; authored milestone drafts do not silently populate signed terms. One live candidate per project; an expired candidate may become STALE and be replaced with a fresh UUID at the same next version. It is not edited or deleted. An unexpired signature cannot be revoked by an API status change. prevHash is the previous active manifestHash, zero for v1 (ADR 0001). Optional proposalId binds exact reviewed changes.

Version amendments use the verified funded-state adapter in 05: funded bodies and shared scope remain pinned forever; unfunded work may change through unanimous signatures. Funding between freeze/sign/build is rechecked. Unavailable or unconfirmed funding identity fails closed. Registry signatures alone cannot enforce prose or funding policy.

Confirmation requires the configured registry runtime-code hash, expected chain, successful canonical receipt with at least the configured confirmations (default 2), matching activation selector/event/source/project/version/hashes, matching registry state and fixed parties. An uploaded txHash alone never sets ACTIVE. Repeated confirmation of the same canonical transaction is idempotent; a different tx for a confirmed candidate conflicts. Reorgs fail closed and require reconciliation; a background importer/indexer is not implemented. The API cannot sign or broadcast transactions.

Login limits: 20 requests/IP and 5/email per 15 minutes, 30 verifies/IP per 15 minutes; 120 authenticated mutations/user/minute. Counters commit independently of rejected requests; forwarded IP headers are not trusted. JSON bodies are capped at 256 KiB; manifests at 100 milestones. Cursors are opaque UUID values, default page size 20, maximum 100.

## Evidence and protected settlement routes — implemented locally

| Method + path | Request → response / permission |
|---|---|
| POST /projects/{p}/milestones | terms draft, allocation array → milestone revision; lead |
| POST /projects/{p}/tasks | milestoneId,assignee,title,criteria → task; lead |
| PATCH /tasks/{id} | allowed fields/status → task; assignee status only, lead edits unsigned draft criteria |
| POST /projects/{p}/proposals | type,baseVersion,changes,rationale → open proposal; contributor/client |
| POST /proposals/{id}/votes | vote → tally; contributor; advisory |
| GET /projects/{p}/integrations/github/install | → installationURL; authorized lead; owner performs installation |
| POST /webhooks/github | raw signed body → 202 after durable persist; no session, HMAC |
| POST /projects/{p}/evidence/upload | multipart text file + taskId + summary → RECORDED evidence; own task, derived milestone, Idempotency-Key |
| POST /projects/{p}/evidence/import | integrationId,pullNumber,taskId → SOURCE_VERIFIED or RECORDED; own task, authorized repo only |
| GET /projects/{p}/evidence | filters contributor/milestone/task/level → records |
| POST /projects/{p}/evidence/batches | recordIds → root,proofs; own contributor, separate ANCHOR intent |
| GET /evidence/{id}/proof | → canonical payload,leaf,proof,root,anchor status, explorer reference; authorized only |
| GET /projects/{p}/settlement | → pinned milestones/tranches, token balance & freshness |
| POST /projects/{p}/tx-intents | action + milestoneId + payee? + args → intent + transaction request; actor rules below |
| POST /tx-intents/{id}/broadcast | txHash → verified status; exact chain/from/to/calldata/value, canonical receipt/event and stored tranche facts |
| POST /tx-intents/{id}/replacement | txHash → recover an already-public same-nonce speed-up; original actor + currently bound fixed party, no signing/broadcast |
| GET /tx-intents/{id} | → pending/confirmed/reverted/reorged/unknown |
| POST /projects/{p}/disputes/draft | milestoneId,payee,reason → reasonHash, draft case; client/payee |
| GET /projects/{p}/disputes | → case list scoped ACL |
| GET /disputes/{id}/export | → bounded private project ZIP; participants only, snapshots omitted |
| POST /disputes/{id}/decision-draft | awardPayeeUnits, rationale, referenced records → decisionHash; resolver only |
| POST /projects/{p}/disputes/decision-draft | complete milestone/payee award document → decisionHash; fixed resolver |

Additional implemented reads: GET project milestones/tasks/proposals, GET /tasks/{id}, GET /proposals/{id}, GET /evidence/{id}/snapshot, POST /evidence/verify, POST /evidence/batches/{id}/confirm and GET project evidence/export. GitHub uses POST /integrations/github/identity for identity OAuth, POST project integrations/github/authorize for an explicit installation/repository grant, GET /integrations/github/callback, GET project integrations/github and DELETE /integrations/github/{id}. Generated OpenAPI is authoritative for exact names and shapes. AI suggestions remain deferred P1.

Task PATCH uses expectedRevision; assignee may change coordination status only. Signed criteria cannot change through task PATCH. Milestone POST appends an immutable expectedRevision-based draft only if unfunded. Proposal bodies/electorates are immutable; votes replace the voter's latest advisory choice. Task ACCEPTED is self-report, never client tranche acceptance.

## Transaction intent shape
```json
{"id":"uuid","action":"FUND","status":"PREPARED","txHash":null,"expiresAt":"ISO timestamp","transaction":{"chainId":44005,"to":"0x...","data":"0x...","value":"0","expectedFrom":"0x...","gasEstimate":"integer string","summary":{"milestoneId":"0x...","amountUnits":"180000000"}}}
```
Wallet performs actual signing. Simulate using eth_call and estimate gas before preparation; verify chain/contract identity and amount. Actions: APPROVE_TOKEN (exact budget), FUND (client), ANCHOR (own contributor batch), SUBMIT (payee), ACCEPT (client), DISPUTE (client/payee), RESOLVE (resolver), CLAIM and TIMEOUT (participants through API; anyone on-chain, fixed recipients). ACTIVATE retains the separate agreement route. Intent payloads are immutable, 5-minute preparation windows with actor/action/idempotency binding; conflicting reuse is 409. The API never signs or broadcasts. An uploaded hash alone cannot confirm payment. UNKNOWN/PENDING/CONFIRMED/REVERTED/REORGED/EXPIRED remain distinct. Contracts enforce independently of API access.

Settlement views are live verified confirmed-block reads; project financialSummary remains null in the general DTO, use /settlement explicitly. Phase 3 adds continuous external event backfill and canonical recovery. GET /projects/{id}/sync exposes UNINDEXED/SYNCING/CURRENT/NEEDS_MANIFEST/REORGED/UNAVAILABLE, confirmed checkpoint, retry/error and missing manifest versions. GET /projects/{id}/chain-events provides ACL-scoped cursor pagination including orphaned history. POST /projects/{id}/agreements/import accepts only an exact indexed canonical commitment and verified manifest/deployment/parties. Agreement DTOs distinguish historicalConfirmation from current canonical confirmation. GET /projects/{id}/disputes/documents reads private scoped narratives; POST /projects/{id}/disputes/response-draft permits only the client or this payee while DISPUTED, binds the actual reasonHash and grants no financial authority. Generated OpenAPI is authoritative. Error DTOs are generated globally, including validation detail and requestId. Multipart uploads use Origin/CSRF/ACL and bounded validation.

Replacement recovery (ADR 0006): ordinary `/broadcast` still rejects another hash. The explicit `/replacement` route permits only PENDING/UNKNOWN broadcasts without a historical confirmation, after checking no original receipt/mined block and matching chain/from/to/calldata/value plus the original sender nonce. `IntentView.broadcasts` exposes append-only `{txHash,nonce,replacesHash}` history (maximum 64). Nonce must be recorded or independently read from the still-visible original; unknown legacy nonce fails closed. Exact active-hash retries are idempotent; superseded hashes, cancellations/changed payloads and mined/confirmed/reverted/reorged intents cannot be substituted. Recovery reuses the same canonical receipt/event/state checks and grants no new signing authority or preparation lifetime. Actor authorization, generated types and financial commitments remain unchanged.

## Integration contract
Generate OpenAPI/ABI and commit deterministic artifacts. Current shared agreement fixture compares canonical bytes, proofs, digest and five signatures across JS/Python/Solidity. Backend component tests explicitly mock RPC; the separate registry E2E uses real PostgreSQL, SMTP and Anvil. Aevum deployment preparation is read-only until a user-controlled test wallet broadcasts. Health `/health/live`, `/health/ready` includes DB/heartbeat-worker/RPC freshness separately; it is foundation readiness, not payment readiness, email delivery or contract-finality acceptance. No sensitive details returned in error payloads.
# Phase 4 provider-boundary refinement — 9 December 2026

Analysis creation accepts optional `maxProviderRequests` (strict integer 1–4, default 4). The selected cap is stored with the job, bound to the idempotency key and enforced before outbound provider calls. Reusing a key with a different cap returns conflict. A caller cannot lower a running snapshot's cap by starting a duplicate request; successful cached results can be read without new calls. Other authorization, sharing, quota, version and financial controls are unchanged.

Provider prompt v3 uses enumerated citation handles from the authorized snapshot; the server resolves them to exact public `sourceId/start/end/quote` citations before existing validation. Unknown or augmented handles are rejected. This is an internal wire protocol, not permission to accept unsupported requirements or change commitments.
## Remaining-engineering additive endpoints — 12 December2026

Existing assessment preview/queue/history/cancel endpoints accept exact `selectedSpans` and `witnessIds`; content requires `shareSelectedContent=true`, with unchanged per-user budget and freshness checks. `.../intelligence/witnesses`, `.../witness-reviews` and `.../witness-attestations` record immutable claimed reports, separate human observations and configured-issuer execution attestations. New findings receive authenticated server project identity; model project identity is null on the wire. `GET /intelligence/analyses/{id}/preference-history` returns new append-only observations without historical reconstruction.

`POST/GET /projects/{id}/execution-reviews` provides canonical eligibility, bounded optional local mandate validation and simulation only. `POST .../{review_id}/execute` always403 after ACL checks. It never reserves, signs or broadcasts. These states are distinct from existing human-wallet transaction intents and offline operator-journal observations. Generated OpenAPI/types are authoritative; no contract ABI or financial rule changes.


## Remaining-engineering implementation addendum — 12 December2026

Assessment preview/queue/history/cancel accept exact selectedSpans and witnessIds with new shareSelectedContent consent. Witness/report review/attestation endpoints enforce project/criterion/hash/revision/trust checks. Preference-history GET exposes observed records only. Execution-review POST/GET optionally validate/simulate a signed local31337 mandate; execute always403 after tenant checks. Generated packages/shared/openapi.json and api.d.ts are authoritative implementation schemas; no model signing route.

## Linked discussion and participant reviews (migration 0016)

POST /projects/{project_id}/intelligence/discussion accepts an optional link for an issue. TASK, MILESTONE (draft revision UUID), PROPOSAL and EVIDENCE (bytes32) reference a project record by targetId. A task link identifies the task, not a frozen copy of its editable text. REQUIREMENT uses targetId for a successful analysis in this project and issue, requirementId for the original suggestion and decision CORRECT, REJECT or APPROVE. The message supplies the correction or rationale. This is an append-only opinion on wording, including for previous runs of the same agreement version. It never satisfies a freshness, consent, vote, signature or payment check. Different agreement versions conflict. REQUEST_COMPLETION and REQUEST_CANCELLATION have no target or execution semantics. Funded projects cannot be cancelled under 05.

GET project intelligence returns these links with the original event. Previous events have a null link. The project lock and expectedSequence guard concurrent posts. The original analysis remains unchanged. A new message changes discussion freshness. Text may enter a later explicitly authorized analysis as an untrusted statement. A pointer does not fetch additional model content. The overview holds 100 events, 30 issues and the 20 most recent analyses.

GET /projects/{project_id}/intelligence/discussion/{event_id}/original resolves the reviewed requirement, including its original citations, after it leaves the recent analysis window. Access is scoped to the project, issue and recorded version. Missing, foreign and unrelated events return 404. This read cannot queue a model or make a historical suggestion actionable.

## Activity, history and notifications · 0017

- GET /projects/{project_id}/activity returns a descending keyset page. Filter with kind, by (actor UUID), entity, q, start and end (inclusive UTC calendar dates). The opaque event key is supplied as cursor or as event for one record. Page size is 1–100. Use a fresh first page when a source leaves the projection. Entity may match a direct record, a related record or a discussion pointer. Actor is null when the source does not identify the acting user.
- GET /projects/{project_id}/source?event=... reads scoped record details. Historical links use the fragment #activity/{project_id}/{event_key}. GET /projects/{project_id}/citation?analysis=...&sourceId=... reads a source actually cited by a completed job in the project. It does not queue inference.
- GET /projects/{project_id}/tasks/{task_id}/revisions returns up to 25 snapshots. Pass before=revision for earlier revisions. Task description and dueDate are optional coordination fields. A null dueDate on PATCH clears the date. The signed metadata checks and assignee-only status rule still apply.
- GET /projects/{project_id}/intelligence accepts issueId to select an older issue and before for a strictly earlier sequence. The previous 30/100 limits now describe read windows, not write limits. New messages require the current project-wide nextSequence regardless of page. AI source and request limits remain separate.
- GET /inbox uses the same cursor scheme for the signed-in recipient. POST /inbox/read takes keys, up to 100, with normal Origin and CSRF requirements. The server rejects the whole batch if any event is unavailable to this recipient. Repeated read acknowledgments are idempotent. No email, external push, vote or acceptance is triggered.
- Repeating the current vote and identical note returns the current proposal after membership, electorate and version checks. It creates no additional observation or notification. A changed vote or note is a new observation. Replaying an earlier choice after a different vote is a new action.
