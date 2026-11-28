# 08 — API specification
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

Agreement freeze consumes the complete validated manifest because milestone/task authoring is deferred. One live candidate per project; an expired candidate may become STALE and be replaced with a fresh UUID at the same next version. It is not edited or deleted. An unexpired signature cannot be revoked by an API status change. prevHash is the previous active manifestHash, zero for v1 (ADR 0001).

Version amendments currently preserve existing project scope and all existing milestone terms, allowing prospective milestones to be appended. This conservative implementation restriction remains until the escrow funded-snapshot adapter can distinguish funded from unfunded work; it does not change the normative amendment policy in 05/07. Registry signatures alone cannot enforce prose or funding policy.

Confirmation requires the configured registry runtime-code hash, expected chain, successful canonical receipt with at least the configured confirmations (default 2), matching activation selector/event/source/project/version/hashes, matching registry state and fixed parties. An uploaded txHash alone never sets ACTIVE. Repeated confirmation of the same canonical transaction is idempotent; a different tx for a confirmed candidate conflicts. Reorgs fail closed and require reconciliation; a background importer/indexer is not implemented. The API cannot sign or broadcast transactions.

Login limits: 20 requests/IP and 5/email per 15 minutes, 30 verifies/IP per 15 minutes; 120 authenticated mutations/user/minute. Counters commit independently of rejected requests; forwarded IP headers are not trusted. JSON bodies are capped at 256 KiB; manifests at 100 milestones. Cursors are opaque UUID values, default page size 20, maximum 100.

## Planned routes — not implemented in this slice

| Method + path | Request → response / permission |
|---|---|
| POST /projects/{p}/milestones | terms draft, allocation array → milestone revision; lead |
| POST /projects/{p}/tasks | milestoneId,assignee,title,criteria → task; lead |
| PATCH /tasks/{id} | allowed fields/status → task; assignee status only, lead edits unsigned draft criteria |
| POST /projects/{p}/proposals | type,baseVersion,changes,rationale → open proposal; contributor/client |
| POST /proposals/{id}/votes | vote → tally; contributor; advisory |
| GET /projects/{p}/integrations/github/install | → OAuth/app install URL; authorized lead, state nonce |
| POST /webhooks/github | raw signed body → 202 after durable persist; no session, HMAC |
| POST /projects/{p}/evidence/upload | multipart file + taskId + milestoneId + summary → RECORDED evidence; own contribution |
| POST /projects/{p}/evidence/import | repoId,PR number,taskId → verified/unmatched evidence; scoped repo only |
| GET /projects/{p}/evidence | filters contributor/milestone/task/level → records |
| POST /projects/{p}/evidence/batches | recordIds → root,proofs,anchor tx request; own contributor or operator |
| GET /evidence/{id}/proof | → canonical payload,leaf,proof,root,anchor status, explorer reference; authorized only |
| GET /projects/{p}/settlement | → pinned milestones/tranches, token balance & freshness |
| POST /projects/{p}/tx-intents | action + milestoneId + payee? + args → intent + transaction request; actor rules below |
| POST /tx-intents/{id}/broadcast | txHash → pending; validate transaction matches intent (chain/from/to/calldata), indexer verifies receipt |
| GET /tx-intents/{id} | → pending/confirmed/reverted/reorged/unknown |
| POST /projects/{p}/disputes/draft | milestoneId,payee,reason → reasonHash, draft case; client/payee |
| GET /projects/{p}/disputes | → case list scoped ACL |
| GET /disputes/{id}/export | → async job or short-lived URL; parties/resolver only |
| POST /disputes/{id}/decision-draft | awardPayeeUnits, rationale, referenced records → decisionHash; resolver only |
| POST /projects/{p}/ai/suggestions | type,authorized context IDs → structured suggestion + sources; P1 |

## Planned transaction intent shape
```json
{"id":"uuid","action":"FUND","chainId":44005,"to":"0x...","data":"0x...","value":"0","expectedFrom":"0x...","summary":{"milestoneId":"0x...","amountUnits":"180000000","symbol":"tUSD8"},"expiresAt":"2026-12-01T00:00:00Z"}
```
Wallet performs actual signing. Simulate using `eth_call` before write, verify active chain/contract config, validate user-readable amount. Actions: ACTIVATE, APPROVE_TOKEN (exact amount), FUND (client), ANCHOR (contributor/operator), SUBMIT (payee), ACCEPT (client), DISPUTE (client/payee), RESOLVE (resolver), CLAIM, TIMEOUT (anyone, fixed recipients). `broadcast` does not assert success. Contracts enforce independently of API. Provide direct explorer link on receipt. API not gatekeeper of on-chain access.

## Integration contract
Generate OpenAPI/ABI and commit deterministic artifacts. Current shared agreement fixture compares canonical bytes, proofs, digest and five signatures across JS/Python/Solidity. Backend component tests explicitly mock RPC; the separate registry E2E uses real PostgreSQL, SMTP and Anvil. Aevum deployment preparation is read-only until a user-controlled test wallet broadcasts. Health `/health/live`, `/health/ready` includes DB/heartbeat-worker/RPC freshness separately; it is foundation readiness, not payment readiness, email delivery or contract-finality acceptance. No sensitive details returned in error payloads.
