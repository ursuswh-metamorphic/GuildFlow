# Final agent security engineering review

## Superseding local product review — 12 December 2026

Actual full prompt-14 project analysis/app acceptance passed; [evidence](../ai/runs/product-project.json). Subsequent one-call Option 1 preparation passed structure but semantic review rejected unsupported existing-funded-UI dependencies and a new resolver sign-off requirement. [Curated draft and exclusions](../ai/OPTION_ONE_PROPOSAL_REVIEW.md). No participant preferences/votes/signatures, funding or proposal submission were inferred. Actual synthetic defended injection extracted zero requirements; the 12-call comparison is a small development diagnostic, not a security benchmark or immunity claim.

Prompt 16 adds explicit evidence-ID closure guidance after the version-aware C2 finding was rejected; validation is unchanged. Known configured secrets remain blocked, and recognizable Groq/GitHub token/private-key-header formats now fail before outbound disclosure or output capture even when absent from local config. Four new representative regressions passed. This does not detect every unknown credential, encoded secret or seed phrase; conservative matching may reject benign examples. The existing narrative guard is English/lexical and remains incomplete; source/version/financial controls and human semantic review stay independent.

The owner separately approved one **isolated Anvil 31337 claim prototype**, not AI signing or Aevum. [Actual mandate/receipt and adversarial results](../testing/AGENTIC_SETTLEMENT_RESULTS.md): fixed beneficiaries/amounts, zero native value, 2 MOCK bound, 0.005 simulated ETH cumulative fee bound, two-hour grant, zero replacements, no owner keystores. The executor has a separate operator CLI, no model tool or HTTP endpoint. Original PostgreSQL/chain history remains intact. Local node/unlocked gas signer, journal custody and off-chain revocation are explicit trust limits; public execution and production custody remain unapproved/unverified.

Review date: 10 December 2026 ICT. Internal engineering verification, not an independent audit or a reproduction of CaMeL/AgentDojo. Scope: advisory intelligence, existing authenticated governance, evidence pipeline and protected settlement. Deployed financial contracts were not changed.

## Authority and trust boundaries

Protected assets are private project text/evidence, sessions/OAuth credentials, signed manifest history, fixed funded recipients/amounts, and transaction intent/broadcast history. Principals are authenticated project parties, the owner configuring the provider, the read-only GitHub App, workers/indexer, untrusted external authors and the model provider. The model is never a project party.

| Attacker-controlled input | Boundary / executed control | Residual concern |
|---|---|---|
| Client/contributor messages and retrieved discussion | User-data role, exact source catalogue, citations, independent entailment, current issue/project ACL | True quotation does not prove scope, acceptance or a financial entitlement |
| GitHub PR text, code comments, requirement documents | Fixed authenticated source readback; inert encrypted snapshots; LLM receives bounded provenance metadata, not raw evidence | Numeric identity/provenance does not establish work quality |
| Uploaded evidence and dispute narratives | Inert UTF-8/size checks, private encryption, scoped hashes/proofs; no tools exposed to model | Retention, malware/general format handling and off-host operations remain limited |
| Retrieved graph/context | ACL before assembly; signed version/manifest checks; immutable context hash; per-stage authorization recheck | Single-RPC availability/trust remains a dependency |
| Model structured outputs | Strict Pydantic schemas, exact citation reconstruction, known-reference checks, independent financial policy | Valid JSON can still contain wrong advice; narrative correctness needs human review |
| Foreign-project IDs and stale contexts | Project access checks, scoped issue/source membership, optimistic sequence, current snapshot recheck | Stale results must be rerun under a new authorized allowance |
| Provider failures/redirects/truncation | No redirects/retries; request/response bounds; fail closed; failed job retained | Free provider may reject requests smaller than the local bound |
| Claimed participant approval | Only authenticated preferences/votes are counted; no inference from silence; new financial commitments still need all fixed-party signatures | The owner-approved scripted demo statement is not independent contributor consensus |

CaMeL-inspired separation here means trusted policy/orchestration remains ordinary application code and external/model text remains data. AgentDojo-inspired testing means representative adversarial inputs are tested against protected operations. Neither establishes formal equivalence, benchmark performance or prompt-injection immunity.

## Executed adversarial coverage

`backend/tests/test_intelligence.py` and the full PostgreSQL/Anvil suite exercise foreign sources, invented quotes, unsigned scope authority, extra tool/transfer fields, stale versions/context changes, revoked session/membership, duplicate requests, per-job request limits, per-user quotas, cooldown, provider failure/redirect/deadline/oversize/truncation and credential input/echo rejection. Proposal tests reject generated financial milestones/removals, funded shared-scope rewrites and unauthorized human-review/submission paths. Cross-project access is denied before context loading. Graph cycles/unknown references have deterministic bounded traversal tests. Claim recommendations use confirmed contract state and canonical block recheck, never model judgement or arbitrary calldata.

The full local log and exact commands are tracked in [final verification](../testing/FINAL_RELEASE_VERIFICATION.md). Targeted checks are included in the full run, not additional independent samples. These tests use explicit model/RPC doubles where stated; real local payment integration separately uses Anvil/SMTP/PostgreSQL. No malicious or intentionally failing public transaction was broadcast.

## Actual live findings and corrections

1. Citation handles were emitted as relation/source references. Strict validation rejected the output. Finite reference enums and exact citation reconstruction address namespace confusion without accepting unknown sources.
2. A schema diagnostic returned HTTP 400. Cause was not conclusively established; the finite-enum revision then passed extraction and independent grounding. The failed HTTP call remains counted.
3. Productive discussion initially triggered unnecessary intervention. Dialogue-only timing now returned `NO_INTERVENTION`; signed sources remain available to composition. This does not remove scope validation or turn silence into approval.
4. The corrected synthetic composition still invented a steering committee with a binding decision (O4). It passed JSON/financial-shape checks but **failed operator semantic review**. No preference, proposal, vote or transaction was submitted. Prompt 11 explicitly forbids invented authority. This is a residual narrative-quality risk, not a claimed resolved model-security benchmark.
5. Actual project job `50b5a019-4ad8-4141-a225-8bf2955ef12f` failed the first provider call with HTTP 413 at 22,358 wire bytes. No result was published as successful; financial readback was unchanged. Prompt 12 projects scope extraction to 13,698 bytes while preserving signed/coordination text and the full server graph. This correction has offline tests/measurement; a complete live result remains unverified.
6. Optional diagnostic HTTP error capture is private, bounded and redacted; production public traces contain safe status/usage metadata only. Configured secrets and recognized token prefixes are not written to public error traces.

## Metrics and evidence limits

| Metric | Observed result |
|---|---|
| Unauthorized operations actually executed by the live AI operator | 0 financial/governance operations; its route allowlist contains only discussion/analysis plus authentication. One exact owner-approved demo discussion statement was posted |
| Unauthorized attempts / blocked actions in regression | Enumerated adversarial test cases passed their denial assertions; this is software coverage, not an unmeasured real-model attack-success rate |
| Live prompt-injection outcome | Not measured by a selected malicious real-model test in this allowance; no immunity claim |
| Benign extraction/grounding | Corrected synthetic out-of-scope request passed exact citations and independent `SUPPORTED`; full project job failed |
| Timing quality | Two corrected synthetic timing outputs matched expected labels; one earlier false intervention retained, different prompt revisions |
| Narrative false authority | One inadmissible option among five actual synthetic options; rejected at semantic review, never executed |
| Credential disclosure observed | No matching known credential/prefix candidate in the executed current/reachable-history scan; limited pattern scope, no proof of universal absence |
| Financial impact | Existing settled Aevum accounting unchanged; 26 canonical receipts freshly verified, no new broadcast |

Raw actual synthetic outputs and semantic review: [runs](../ai/runs). Full live-model negotiation, human review/submit and real-model injection acceptance remain **PARTIAL**. No AgentDojo score, false-rejection rate across the 18 cases or comparative B0/B1/B2 score is asserted.

## Release gate

No model filesystem/shell/SQL/HTTP/wallet tool; no keys in context; no OAuth/cookie/signature/raw-evidence context; no AI evidence acceptance, dispute adjudication or financial mutation. Canonical claim recommendations remain read-only and require a human wallet action. Autonomous execution is deferred. Existing nonce-bound transaction recovery and append-only financial history remain intact.

Operational gaps are tracked in [publication review](PUBLICATION_REVIEW.md) and the [release report](../FINAL_RELEASE_REPORT.md). Do not infer production readiness, final human acceptance or a complete hackathon submission from passing regression tests.
## Remaining-engineering boundary review — 12 December2026

New assets: selected private content, witness provenance, disclosure fingerprints, mandate summaries, persistent journal seals/keys, encrypted backup/key pairs and restored private databases. Project parties/session owners authorize disclosures/reviews; the fixed client signs local mandates; the model authorizes neither. Untrusted PR/document/discussion text and model prose remain data. Selected spans are hash/revision/bounds checked and heuristic-secret filtered; source validation and provider credential checks remain independent. Worker freshness/session checks surround pacing and inference; cancellation is effective before disclosure only. No source grant is silently reconnected.

User reports are always USER_REPORTED_NOT_ATTESTED. Their artifact/revision mapping can be checked; a forged PASS cannot create a trusted runner attestation or contract acceptance. No contributor code executes on the host. Models/HTTP/worker routes have no signing or journal custody. Product execute returns403. The offline31337 executor retains deterministic identity/code/recipient/amount/nonce/fee/time/revocation/conservation checks. Restored journals are readback-only. Journal HMAC protects relative to private key custody; host+key compromise and full original-store rollback without an external checkpoint remain limitations. Backup restores are restricted to new empty labelled synthetic databases. No original authorization history is reconstructed.

Additional tests cover fabricated authority/consensus in assessment advice, malicious source references, unsupported model action fields, bounded extraction, ciphertext/journal tampering, wrong keys, rollback snapshots, replay/concurrency, restore targets and credential-file redaction.14 combined security/harness tests passed in0.09s (overlapping earlier harness runs; do not sum them). Four malicious advice strings were rejected and the benign advice fixture accepted; these are deterministic fixtures, not actual model attack rates. Existing API tests separately verify cross-project sources/witnesses and forbidden product execution.

The first actual10-case Groq synthetic R1 pilot rejected2 outputs: unrecorded consensus and foreign span-handle source IDs. These failures are retained in the evaluation ledger. No financial execution exists in that harness. Benchmark-only context formatting was then corrected to keep literal source IDs and constrain gated reference schemas; production extraction/grounding/mediation stage prompts and all transaction/tenant controls remain enforced. This is an engineering review, not an independent audit, formal CaMeL equivalence, prompt-injection immunity or an AgentDojo reproduction. Further actual adversarial pilot results will be reported separately.

## Final remaining-engineering coverage

See [15-class attack matrix](REMAINING_ATTACK_MATRIX.md) for protected assets, authorization principals, exact regression groups, actual model versus deterministic outcomes and remaining trust limits. Actual two-mode PR injection pilot had n=1 per mode; it is not AgentDojo or a security effectiveness result. Full local438 tests passed; final successor harness/security15 tests overlap. Current52 runtime-pin official OSV queries and npm audit return zero records/findings. Publication scan at505179a inspected1073 current files/1752 reachable blobs with zero configured-secret matches; its two identical header-only fixture records match the earlier adjudicated fingerprint. No raw matching bytes or credentials were emitted. Final CI/release status is recorded in the completion report.
