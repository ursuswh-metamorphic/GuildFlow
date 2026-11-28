# 06 — Evidence protocol (normative)
Objective: preserve provenance, integrity, attribution claims and acceptance history. A hash proves commitment to bytes, not real authorship, effort, correctness, or legal truth. Source account may be compromised or shared. Human review remains necessary.

## Acquisition & trust levels
- RECORDED: user upload/URL, claimant attribution, not source verified.
- SOURCE_VERIFIED: GitHub App API confirms resource/version, authenticated account mapping and source metadata; does not guarantee author identity or quality. If mapping uncertain retain RECORDED / unmatched; user review.
- ACCEPTED: separate client on-chain acceptance fact for specific submission root; never mutate record's verification level retroactively.

GitHub App minimum permissions: metadata/read, contents/read, PR/read; webhook pull_request and push as needed. Validate HMAC-SHA256 of raw body in constant time; dedup delivery ID; fetch source server-side via installation token. Link GitHub identity via authorized account; store immutable numeric account ID, repo ID, PR number, head/base/merge SHA, state, observed timestamp, source URL, actor ID, snapshot digest. Avoid treating git author email as proof. For manual file, enforce size/type limit and scan; no remote arbitrary URL fetching (SSRF). Store minimal metadata; optionally private snapshots/deliverable bytes with user consent, never public code. GitHub App installation/token scoped to repo; disconnect stops ingestion, doesn't erase committed roots.

## Canonical record
Example shape (values illustrative):
```json
{"schemaVersion":"1","evidenceId":"0x...","projectId":"0x...","milestoneId":"0x...","taskId":"uuid","contributor":"0x...","sourceType":"GITHUB_PR","sourceId":"repo:123:pr:42","sourceRevision":"sha","sourceActorId":"12345","observedAt":"1796000000","verificationLevel":"SOURCE_VERIFIED","contentHash":"0x...","supersedes":null,"summary":"Implement agreed endpoint"}
```
`contentHash=keccak256(raw snapshot or uploaded file bytes)`. Canonical record JCS RFC 8785; `recordHash=keccak256(UTF8(JCS(record)))`. IDs bytes32, time integer decimal strings, address lower-case. Add random evidenceId; do not hash low-entropy confidential text alone; roots still public metadata. `leaf=keccak256(bytes.concat(keccak256(abi.encode(recordHash))))`; StandardMerkleTree types `["bytes32"]`, sorted pairs. Store exact canonical bytes, raw snapshot digest, leaf, root, proof, tree dump, algorithm version. Tests must compare Python/TS/Solidity golden vectors, including Unicode, changed byte, odd leaf count. No ad hoc Merkle padding.

## Batch & anchor
One batch scoped to `(projectId,milestoneId,contributor)`; contributor or authorized anchor operator records nonzero root in EvidenceRegistry. Backend restricts all selected records to same scope; on-chain records scope, submitter, block time and root, not file contents. Any party can independently verify proof against recorded root. Anchor operator can lie or censor; scope + explicit payee submission and client review mitigate; operator cannot release funds. Payee may self-anchor if service unavailable. No claim of cryptographic source attestation beyond actual API verification.

Evidence batch append-only; corrections create new record referencing supersedes and new root. Payee selects final submission root, signs on-chain submission. After submit, supplementary roots can be anchored/exported but cannot replace submitted root; resolver can consider supplements. No edits to the submitted evidence record or acceptance history.

## Evidence package / privacy
Export restricted ZIP: manifest versions, signatures, evidence canonical records, authorized snapshots or digest-only with explicit missing flag, Merkle proofs, tx/block/explorer references, proposal/votes, acceptance/decision events, optional AI summary with record references and uncertainty. Include `verify` instructions (recompute record hash, leaf, proof, root and verify event on chain). Resolver granted project-specific access only. Objects encrypted at rest, pre-signed download, access audit, retention policy with deletion option for raw data subject to dispute hold; roots persist, deleted bytes reduce verifiability. MVP demo synthetic/public repo only. Never send sensitive raw data to LLM without explicit permission.
