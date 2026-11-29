# 10 — Security specification & threat model
MVP testnet only. Trust boundary: user wallets, browser, API/DB/object storage, GitHub, optional LLM, anchor operator, resolver, public RPC/chain. None of the backend/AI/lead roles has authority to transfer other parties' funds. Contract is source of truth for financial state. Treat all off-chain text, uploads, external repo content and LLM output as untrusted data.

| Threat | Controls | Test |
|---|---|---|
| Lead changes signed split | EIP-712 all parties, immutable funded snapshot, proof-bound terms | TC02, TC04 |
| Client refuses to respond | signed review/challenge timer, permissionless timeout/claim | TC10 |
| Payee submits bogus evidence | provenance label, scoped roots, client challenge, resolver; no automatic proof of quality | TC03, TC05 |
| Resolver malicious/absent | separate resolver wallet, only disputed tranche and capped award; agreed fallback; no appeal in MVP | TC06, TC11 |
| Replay / stale version | chain/registry domain, sequential version, prevHash, expiry, signature recovery | TC09 |
| First-activation namespace squatting | client-prefixed bytes32 project ID + mandatory client signature; fixed parties thereafter | Registry adversarial test / ADR 0002 |
| Double payout/funding, reentrancy | terminal states, unique milestone, CEI, SafeERC20, nonReentrant, fuzz | TC07, TC12 |
| Token substitution/rounding | immutable tUSD8, balance delta, base units, budget conservation | TC12 |
| Cross-project access / IDOR | server project ACL on each operation; role checks; unauthorized 404/403 | TC13 |
| Forged webhook / repeated events | HMAC raw body, delivery dedup, source API readback | TC14 |
| Evidence tampering / deleted storage | canonical bytes, digest, proof, independent anchor; missing flagged; backup | TC03, TC15 |
| Prompt injection in PR/chat | treat content as data, schema-only suggestions, no signing/tx/write tools; no raw secret payload | TC16 |
| RPC lies / reorg | verify receipt/log source, confirmations, block hash and reconciliation | TC17 |
| Malicious file/URL | type/size limit, private storage, scan, no arbitrary fetch, sandbox preview | TC18 |
| Wallet phishing / key leak | explicit readable signing, correct network/address, CSP, no seed/private key inputs | TC19 |
| Project spam / resource exhaustion | quotas, rate limits, bounded arrays/work queues, retry cap | TC20 |

## Critical implementation controls
- No private signing keys for users stored server-side; deployer/anchor keys isolated in secret manager/env, separate from wallets. Anchor operator has no money authority. Do not log secrets, raw signature challenges, invite tokens, private blobs or full request bodies by default.
- EIP-712 signatures verify low-s via OZ ECDSA; EOA-only MVP. Wallet binding challenge one-time/short TTL, bound to app domain and chain, session CSRF. Public explorer address is not legal identity.
- Restrict GitHub App to read-only repo permissions and expiring installation tokens; verify OAuth state. Source account ID mapping not author email. No public evidence files or confidential source in demo repository.
- API validation, output encoding, CSP, no unsafe HTML from Markdown, signed short-lived object URLs, upload max 10 MB initial, allow PDF/text/images/zip only if safely handled (no automatic archive extraction). Server-side scan or block unsupported file types. Never fetch untrusted arbitrary URLs.
- AI context least privilege; allowlist fields; schema validation; show citations and uncertainty; no agent tool access to wallet, secrets, privileged actions. Explicit user action always required.
- Protect resolver route and export; resolver decision hash binds canonical rationale and referenced records; on-chain award bounded by amount, cannot touch undisputed funds. No unilateral admin recovery or pause for demo; immutable contract bug cannot be fixed in place. Disclose limitations before funding.

## Known residual risks / release conditions
First-slice controls: hashed one-use email/session/invite secrets; session/origin/chain-bound wallet challenge; Secure HttpOnly SameSite=Lax cookies (explicit loopback-only development exception); synchronizer CSRF, exact CORS origin, durable rate limits, 256 KiB body quota, strict error redaction, PostgreSQL partial uniqueness and immutable commitment triggers. EOA signatures require canonical 65-byte r/s/v and low-s. Signing/activation require fresh verified RPC state; backend RPC methods are read-only. Runtime code hash and canonical receipt/event/state checks guard registry identity. These are component-tested controls, not a production security audit.

The funded-state adapter verifies code/dependency identity and latest/confirmed funding snapshots, preserving funded terms/prose forever while permitting prospective unfunded amendments. Escrow has fixed recipients, resolver-bounded awards, per-tranche locks, deterministic deadlines, exact transfer deltas and atomic rollback. No admin withdrawal, AI execution or user-key storage exists. Confirmation checks exact wallet intent, canonical event and stored tranche facts. Registry hashes cannot attest to prose, authorship, quality or legal enforceability. Two confirmations are a configurable MVP minimum, not proven Aevum finality. A single configured RPC remains a trust assumption; Phase 3 implements bounded external log backfill and reorg reconciliation with canonical receipt/log checks, atomic persistent checkpoints and immutable history. Historical activation observations retain identity/party locks even after orphaning or when no local manifest exists. Unknown prose fails closed as NEEDS_MANIFEST. Generated ABI decoding rejects wrong scope/address/topic count, noncanonical payloads, removed logs, mismatched receipts and block hashes. Reorg fixtures are adversarial component evidence, not Aevum finality proof. Local Mailpit captures synthetic email only; hosted SMTP/TLS remains operator configuration.

Evidence controls include private AES-256-GCM snapshots with scope AAD, immutable records, bounded source bodies/text-only uploads, HMAC-authenticated durable delivery deduplication, scoped read-only App tokens, OAuth PKCE/session-bound numeric identity and fixed GitHub destinations without redirects. Exported source claims do not independently prove authorship. Source text is inert data, never LLM instructions or signing authority. Integration secrets are operator settings, not wallet keys; absent encryption/App configuration fails closed. Production scanning, retention/erasure, key rotation/backups and general evidence-access audit remain open. No production storage/security acceptance is claimed.

Client can dispute to delay; resolver can award unfairly within capped scope; agreed fallback can also be unfair; timeouts depend on network access. Backend can censor evidence or lose raw bytes; users may export proofs, self-anchor and call contracts. Privacy leakage from public addresses/timing/root metadata remains; no anonymity claim. Contract wallet support, key recovery, formal legal agreement, compliance, mainnet audit and operational dispute service not implemented. Before mainnet: threat model review, independent contract audit, chain/asset risk assessment, data retention/legal review and production incident response. Do not describe testnet payouts as real earnings.
