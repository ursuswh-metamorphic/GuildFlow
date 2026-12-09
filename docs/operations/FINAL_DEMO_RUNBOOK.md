# Final demo runbook — preparation and acceptance boundary

The protected payment/evidence demo is runnable. **The full live AI → human proposal story is not yet accepted.** Do not present synthetic component outputs or a failed project job as a successful live project analysis. [Release report](../FINAL_RELEASE_REPORT.md), [evidence index](../submission/EVIDENCE_INDEX.md).

## Environments

| Environment | Purpose / status |
|---|---|
| Existing owner QA, localhost:3001 / Mailpit 28025 | Actual Aevum project `7ef0a3c1-6cb9-4920-b920-f957b51b782f`, signed history and real GitHub evidence. Provider paused. Do not reset or replace wallets |
| Clean Docker, localhost:3100 / Mailpit 28026 | Actual local HTTP/SMTP/Anvil **31337 / MOCK** with explicitly scripted synthetic actors, evidence and payment. [Start/reset guide](REPRODUCIBLE_DOCKER_DEMO.md) |
| Public explorer | Read existing **44005 / official tUSD8** receipts and anchor. No new transaction is required |

Demo roles: client, three contributors including lead, resolver. Existing Aevum actor emails end `-1cd15772413e@example.com`; use the established synthetic accounts. Browser-only MetaMask wallet is separately bound and is not substituted for the signed lead wallet. Do not import keystore keys into MetaMask.

## Preflight

1. Check exact reviewed commit and successful matching CI metadata. Check `/health/ready`, worker/indexer current status, actual RPC chain and canonical contract/code identity. Existing `docs/testing/final-aevum-read.cjs` makes public reads only; its NTFS dependency path is specific to the development host.
2. Confirm private Groq configuration without printing it: `python -m scripts.verify_groq_configuration`; never display env, session cookies or the Mailpit token while recording.
3. Confirm the provider is paused unless executing the separately approved bounded job. Original 11-call allowance is exhausted; additional 12 slots are conservatively reserved with nine observed attempts. Follow-up maximum four is owner-approved but unused.
4. Earliest existing Client daily window: **10 December 2026 21:51:42 ICT**. Recheck context and server policy. Do not increase limits or switch actors to evade them.
5. Use the same approved issue and owner-approved Lead statement at sequence 9. Do not post new discussion mid-job, which would correctly make the snapshot stale.
6. Record stable application windows without credentials or personal browser chrome. Keep actual historical receipts and recorded local walkthrough clearly labeled.

## Bounded live continuation on the owner host

Run only after the normal daily window opens, the existing explicit four-request approval remains applicable, and the same data scope/context is reviewed. The following uses no wallet key or transaction path:

```powershell
powershell.exe -NoProfile -File scripts/final-ai-runtime.ps1 -Action Build
powershell.exe -NoProfile -File scripts/final-ai-runtime.ps1 -Action Enable
cd backend
python -m scripts.release_project_acceptance --owner-authorized-followup-4
cd ..
powershell.exe -NoProfile -File scripts/final-ai-runtime.ps1 -Action Pause
```

Use the pinned Python environment with the locked dependencies. Failed HTTP requests count. An interruption resumes the **same** private checkpoint/idempotency key; no new job or reservation is created silently. An uncertain or terminal failure is not permission to reset the journal. Pause only after terminal completion; if still pending inspect/recover that job first. Never print private input/output files. After a successful full job, inspect citations, scope, paths and all prose for invented authority, then capture actual UI at 1440/768/390. This is still separate from human proposal acceptance.

## Four-minute target walkthrough

| Time | On-screen action / spoken point | Gate |
|---|---|---|
| 0:00–0:35 | Open the existing project and signed agreement. Identify client/contributor/resolver roles and fixed amounts | Show actual current records, not a fixture |
| 0:35–1:15 | Show the client's mobile/calendar request and exact signed-scope citations, grounding and graph paths | Only show a complete real project result after acceptance. Until then disclose the HTTP 413 and partial component evidence |
| 1:15–1:55 | Show mediation timing, neutral options, participant positions and unresolved estimates | Reject invented authority; do not fabricate consensus or independent contributor decisions |
| 1:55–2:35 | Owner reviews/edits/rejects a concrete new **unfunded** proposal, then submits through authenticated governance | Actual human choices required; no empty draft or altered funded scope. Votes do not replace all-party signatures |
| 2:35–3:25 | Show SOURCE_VERIFIED GitHub evidence, independent proof and existing Aevum anchor; open canonical payment/dispute receipts | Hash is not quality. Explain 2 = 1.6 + 0.4 and independent tranches. No fresh broadcast for show |
| 3:25–4:00 | Explain the no-key/no-tool policy boundary and one executed denial case; show exact tests/evidence links | Regression guards are not prompt-injection immunity or autonomous settlement |

The accepted Docker fallback may demonstrate the core locally, with **MOCK/31337** visibly labeled. Its synthetic participant messages/signatures are scripted test actions, not human negotiation. Do not splice a synthetic AI response into an Aevum project scene as if it came from that project.

## Human review checkpoint

After actual AI acceptance, the owner must choose/edit an option and prospective milestone terms (budget, fixed allocations, deadline, signed timers and fallback) or explicitly defer the request. Preserve all settled/funded obligations. Record review, edit, reject and submit actions honestly through existing authenticated interfaces. Request approval for each exact participant action performed by an operator; silence never supplies three contributors' approvals. No new public-chain activation/funding/signing is included in the model allowance.

## Recovery / backup walkthrough

- Provider unavailable: use already verified records and disclose the failure. Show raw trace metadata, not a staged successful output. No automatic retry or paid fallback.
- RPC unavailable: preserve explicit unavailable/pending state and disable financial decisions; use timestamped public receipts as historical evidence, not a current live read.
- GitHub grant revoked: previously stored proof remains inspectable; no new import without separate repository grant.
- Local demo interruption: completed seed is idempotent; partial marker requires inspection. Guarded reset targets only synthetic release volumes, never owner foundation history.
- Recording interruption: retain a clearly dated supporting recording; do not call it a current live run during judging.

## Likely judge questions

**Does AI pay people?** No. It advises; deterministic contracts fix amounts/recipients and humans authorize new commitments. No executor is enabled.

**What is new compared with task management?** Signed scope, source-grounded change review, independent evidence proofs and per-contributor dispute isolation connect coordination to auditable testnet settlement.

**What do hashes establish?** Commitment/integrity/inclusion; source provenance and acceptance are separate. They do not establish quality or authorship.

**What is measured?** 26 actual Aevum receipts, local regressions and transparent small-model trials, including failures. No adoption, full benchmark or formal security guarantee.

**Can I run it?** Yes, the isolated Docker core requires no owner secrets. Live AI/GitHub need separately authorized configuration and data disclosure; final AI/human workflow remains gated until actual acceptance.
