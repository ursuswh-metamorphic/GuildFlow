# 08 — API specification
REST JSON `/api/v1`; OpenAPI generated from Pydantic, generate TS client; no hand-maintained duplicate types. Cookie session HttpOnly Secure SameSite=Lax (local dev explicit), CSRF for mutations, strict CORS. Every endpoint project ACL, role and version checks. Cursor pagination `{items,nextCursor}`. Amounts/timestamps decimal strings where protocol requires; UTC ISO timestamps for display. bytes32/address validated; structured errors `{code,message,details?,requestId}`; status 400 invalid, 401 unauthenticated, 403 unauthorized, 404 inaccessible/not found, 409 conflict/stale, 422 semantic, 429 limit, 503 RPC unavailable. Idempotency-Key for mutations involving tx intents/uploads; repeat same payload returns same response, conflicting payload 409.

| Method + path | Request → response / permission |
|---|---|
| POST /auth/login-request | email → generic 202; rate limit; dev local login only explicitly enabled |
| POST /auth/login-verify | one-time token → session/user; never expose token in logs |
| GET /me | session → profile + wallets |
| POST /wallets/challenge | chainId,address → expiring domain-bound nonce/message |
| POST /wallets/verify | message,signature → verified binding; validate domain, URI, chain, nonce, expiry, signer; consume nonce |
| POST /guilds | name → guild; authenticated |
| GET /guilds | → accessible guilds |
| POST /guilds/{g}/invites | email,role,projectId? → invitation; authorized admin/lead |
| POST /invites/accept | token → membership; email binding |
| POST /guilds/{g}/projects | name,chainId → draft project; admin/member by policy |
| GET /projects/{p} | → project, roles, confirmed financial summary |
| PUT /projects/{p}/parties | wallets/roles → draft parties; lead before activation only |
| POST /projects/{p}/milestones | terms draft, allocation array → milestone revision; lead |
| POST /projects/{p}/tasks | milestoneId,assignee,title,criteria → task; lead |
| PATCH /tasks/{id} | allowed fields/status → task; assignee status only, lead edits unsigned draft criteria |
| GET /projects/{p}/agreements | → version history |
| POST /projects/{p}/agreements/freeze | baseVersion,proposalId? → frozen manifest, typedData, terms proofs; lead |
| POST /agreements/{a}/signatures | signature, signer → collected signatures; authenticated signer bound to wallet |
| GET /agreements/{a}/activation | → transaction request; any participant once complete |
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

## Transaction intent shape
```json
{"id":"uuid","action":"FUND","chainId":44005,"to":"0x...","data":"0x...","value":"0","expectedFrom":"0x...","summary":{"milestoneId":"0x...","amountUnits":"180000000","symbol":"tUSD8"},"expiresAt":"2026-12-01T00:00:00Z"}
```
Wallet performs actual signing. Simulate using `eth_call` before write, verify active chain/contract config, validate user-readable amount. Actions: ACTIVATE, APPROVE_TOKEN (exact amount), FUND (client), ANCHOR (contributor/operator), SUBMIT (payee), ACCEPT (client), DISPUTE (client/payee), RESOLVE (resolver), CLAIM, TIMEOUT (anyone, fixed recipients). `broadcast` does not assert success. Contracts enforce independently of API. Provide direct explorer link on receipt. API not gatekeeper of on-chain access.

## Integration contract
Generate OpenAPI/ABI and commit deterministic artifacts. Fixture JSON for all core response shapes. Backend unit tests mock RPC; integration tests use real Anvil; demo actual Aevum. Health `/health/live`, `/health/ready` includes DB/worker/RPC freshness separately, degraded chain not falsely ready for payments. No sensitive details returned in error payloads.
