# P0 engineering security review — 2026-11-29

Scope: current modular monolith, browser proxy, collector, indexer, deployed contract artifacts and local operational setup. This is an internal engineering review, **not an independent professional audit**. Existing immutable contracts and financial rules were not changed or redeployed.

## Verified defect and fix

The same-origin Next proxy previously called `req.arrayBuffer()` before FastAPI's 256 KiB request limit, allowing excessive memory allocation at the proxy. `apps/web/lib/http-body.ts` now rejects excessive declared lengths before reading, counts actual streamed bytes even when length is absent or misleading, cancels on overflow and buffers only bounded data. The proxy returns 413 with no-store. Three regression tests cover the exact boundary, early rejection and chunked/misdeclared bodies. All 66 Node tests pass. A rebuilt local web container returned actual HTTP 413 / PAYLOAD_TOO_LARGE for 262145 bytes. No business-rule change.

## Reviewed controls and evidence

| Area | Current control / executed evidence | Residual limit |
|---|---|---|
| Authentication/session | Expiring opaque sessions, local email challenge, CSRF and exact-origin checks; auth/ACL tests against PostgreSQL | Real hosted mail/TLS/session policy still requires operational verification |
| Object authorization | Guild/project membership and per-action roles checked server-side; cross-scope and escalation regressions | Never infer authorization from a browser-selected project or model output |
| Input/races/replay | Pydantic bounds, integer amounts, expected revisions, DB uniqueness/idempotency; adversarial API tests | Deployment ingress still needs rate/time/connection limits |
| GitHub OAuth | Session-bound one-use state and PKCE; numeric identity, exact installation/repo grant, minimum App permissions | Owner contributor approval pending; installation alone is not identity proof |
| Webhooks/source | HMAC before durable processing, delivery dedup, bounded fixed-GitHub readback and encrypted canonical snapshots | Actual SOURCE_VERIFIED collection/revocation end-to-end remains gated |
| Financial contracts | Unanimous commitments, immutable funded terms, fixed recipients, independent tranches, bounded resolver, deadline tests, replay and token/reentrancy regressions | 50 passing Solidity tests are not an audit; no defect requiring redeployment identified in this review |
| Chain reconciliation | Receipt/status/code/binding and canonical block checks; historical backfill, checkpoints, rewind/replay tests | RPC provider trust and availability remain dependencies; no actual public reorg induced |
| Evidence trust | Snapshot/hash/proof verifies commitment; source verification is separate from acceptance | Hashes do not prove authorship, quality or correctness; raw content is untrusted |
| Secret handling | Existing encrypted wallets outside Git on NTFS; ValidateOnly confirmed protected user+SYSTEM ACL. GitHub credential ACL user+SYSTEM only | Passwords/keys never entered agent logs; owner retains key custody |
| Network exposure | Docker bindings loopback; existing tunnel permits necessary integration endpoints only. Public root 200, /docs and /api/v1/me 404, invalid webhook HMAC 401 | Temporary tunnel is not production ingress; no new public app exposure |
| TLS/cookies/logs | Hosted template requires HTTPS origin/callback and secure cookies; SMTP STARTTLS; access logs disabled for OAuth query privacy | Local insecure cookies are intentional localhost-only settings; template is not a deployment |

## Executed scans and recovery

- [History scan](../testing/final-p0-history-scan.json): 764 Git blobs, no PEM private-key headers or recognized GitHub credential-prefix candidates. This limited pattern scan does not prove absence of every secret format.
- [npm audit](../testing/final-p0-npm-audit.json): zero known vulnerabilities in the audited lockfile.
- [Python audit](../testing/final-p0-python-audit.json): pip-audit against the complete frozen exported production dependency set reported no known vulnerabilities. Tool warnings about no hashes/--no-deps do not change that limited advisory scope.
- [Local restore drill](../testing/final-p0-local-restore.json): actual pg_dump/pg_restore into an isolated disposable database; migration 0007 and critical table counts matched. First attempt encountered the existing public schema; clean/if-exists retry was restricted to the owned disposable database. Live DB unchanged. Temporary dump/database removed. This is not an encrypted off-host backup drill.
- Complete local suite: 181 Python, 66 Node, 50 Solidity passed, independently counted. See [acceptance evidence](../testing/FINAL_P0_ACCEPTANCE.md).

## Release gates

Latest P0 replacement hardening: explicit readback preserves ordinary hash binding and requires exact sender/nonce/chain/destination/calldata/value, unmined original and no historical confirmation. Migration 0008 adds append-only sequential nonce history with parent locks; atomic rollback and concurrent speed-up tests passed. Original intent payloads/expiry and financial contracts remain immutable. Full local 224 Python/69 Node/50 Solidity passed. Local rollout preserved all committed-history counts. [Evidence, initial failures and remaining actual extension acceptance](../testing/TRANSACTION_REPLACEMENT_RESULTS.md). This is conservative manual recovery, not autonomous signing or a professional audit.

2026-12-02 update: discovered ws advisory GHSA-37g9-w4hg-h9qr behind viem/isows and fixed it with a pinned 8.23.0 override; fresh audit zero, audit threshold unchanged. Real MetaMask exposed a missing EIP712Domain wallet-wire declaration; strict backend verification correctly rejected the signature. Adapter preserves/rechecks the original frozen digest while declaring the domain explicitly; corrected real signature is now verified by backend, without backend/contract relaxation. Real retry/receiver dedup and unchanged durable counts verified. Bind-modal error feedback is inside the active dialog. Restored webhook exposes only the bounded receiver; private endpoints remain 404 and forged HMAC 401. [Current actual evidence and limits](../testing/WEBHOOK_METAMASK_HARDENING.md). Historical scans and pending notes below must not substitute for current results.

No unresolved verified financial-rule defect is being silently accepted. Remaining acceptance gaps: actual browser transaction/balance/recovery, hosted TLS/SMTP/DB verification, encrypted off-host backups, documented retention/hold policy and operational RPO/RTO. Actual contributor OAuth/collection/project revocation and browser bind/typed signature passed in the later evidence. Key rotation needs versioned encryption migration and old-key recovery; never replace the sole evidence key. Hosting template refuses missing required settings but has not been publicly provisioned. Do not call this checkpoint production-ready or final P0 acceptance.
