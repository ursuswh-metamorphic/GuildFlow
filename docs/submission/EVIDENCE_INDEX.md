# Release evidence index

Cutoff: 10 December 2026 ICT. Pushed application/release revision: **95aa54ce3996b81b7754b3a452ae174341907e25**. See the recorded CI file for the exact independently verified SHA; later audit/report/operator commits must not be silently attributed to an earlier CI run.

| Claim / gate | Direct evidence | Limit |
|---|---|---|
| Actual Aevum deployments, 26 receipts, runtime/bindings/conservation | [Fresh public readback](../testing/final-aevum-read.json), [deployed metadata](../../deployments/aevum), [public walkthrough](../testing/AEVUM_LIVE_RESULTS.md) | Read-only recheck; no new public broadcast |
| Actual GitHub source root and proof | [Anchor transaction](https://explorer-test.qday.info/tx/0x910c8064af0763442c5cf681baefdadd4eb4bd0b6c00d415e4cf990ec822e969), [independent proof](../testing/github-anchor-independent.json), [live GitHub results](../testing/GITHUB_LIVE_RESULTS.md) | Project grant intentionally revoked; provenance/inclusion is not quality |
| Fresh redelivery/dedup/revocation | [Hardening](../testing/WEBHOOK_METAMASK_HARDENING.md), [actual redelivery](../testing/github-redelivery-verified.json) | Preserve original result dates; no new provider App registration |
| Actual small LLM results and failures | [Evaluation](../ai/EVALUATION_RESULTS.md), [raw staged attempts](../ai/runs), [computed nine-call summary](../ai/runs/final-budget-summary.json) | No complete successful project job; one actual narrative authority hallucination retained |
| Actual failed project analysis | [Job summary](../ai/runs/final-project.json), [bounded follow-up plan](../ai/LIVE_ACCEPTANCE_PLAN.md) | HTTP 413; follow-up four requests unused, normal daily window pending |
| Human-approved discussion | [Owner checkpoint](../ai/HUMAN_REVIEW_CHECKPOINT.md) | Exact Team Lead demo statement at sequence 9 only; no inferred contributor consensus/proposal |
| Software/security regression | [Final verification](../testing/FINAL_RELEASE_VERIFICATION.md), [270 Python log](../testing/phase4-full-python.txt), [69 Node](../testing/final-test.txt), [50 Solidity](../testing/final-test-contracts.txt), [security review](../security/FINAL_AGENT_SECURITY_REVIEW.md) | Fixtures are labeled; targeted tests not added to full counts; no formal audit/AgentDojo score |
| Matching successful Actions run | [Recorded metadata](../testing/final-release-ci.json) | Exact `sha`, job/step outcomes and URL in the file; refresh after final implementation |
| Independent clean-clone Docker core | [17 scripted action receipts](../testing/final-release-demo-seed.json), [functional readback](../testing/release-demo-verification.json), [restart/snapshot/proofs](../testing/final-release-restart.json), [commands](../operations/REPRODUCIBLE_DOCKER_DEMO.md) | Anvil 31337 / MOCK, not Aevum, model output or human acceptance; four local constructors separate |
| Final pushed-source clone refresh | [Readback](../testing/final-release-source-readback.json), [runtime/clean-clone SHA](../testing/final-runtime-check.json) | Same successful project and volumes, no copied owner files/reseed/reset; flags explicitly inspected without env dump |
| Actual authenticated responsive UI | [30-screen axe/overflow report](../testing/final-product-browser.json), [screenshots](../design/release), [focus diagnostic](../testing/final-focus-check.json) | Lead/client/resolver local records, no interception, no model/wallet action; selected screens manually inspected |
| Actual Aevum failed-job and settled-state UI | [Nine-screen report](../testing/final-aevum-product-browser.json), [screenshots](../design/release) | Read-only actual 44005 records and retained failed model job, not successful AI acceptance; zero model/wallet/financial actions |
| Original signed/evidence/transaction history | [Digest preservation](../testing/final-history-preservation.json) | Eight critical tables match migration-0009 baseline; no row bytes/signatures exported |
| Dependency advisories | [npm](../testing/final-audit.txt), [52 production Python dependencies](../testing/final-python-audit.json), [frozen export](../testing/final-requirements.txt) | Known advisories at check time, not a proof of safety |
| Publication preparation | [Review](../security/PUBLICATION_REVIEW.md), [current/reachable scan](../testing/final-publication-scan.json), [notices](../../NOTICE.md) | Repository remains private; owner license/visibility approval required |

[Pitch content](PITCH_CONTENT.md), [video script](VIDEO_SCRIPT.md), [submission checklist](FINAL_SUBMISSION_CHECKLIST.md), [four-minute runbook](../operations/FINAL_DEMO_RUNBOOK.md), [editable architecture](../architecture/guildflow-release.drawio), [final report](../FINAL_RELEASE_REPORT.md).

No final submission URL, accepted video, successful full-project AI result or public application URL exists in this evidence set. These are explicit remaining gates, not omitted evidence.
