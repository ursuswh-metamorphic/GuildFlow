# GuildFlow product completion matrix · 18 December 2026

Coverage through 5172fd5. The [acceptance ledger](FINAL_PRODUCT_ACCEPTANCE.md) links each scenario to its environment. The [release register](RELEASE_BLOCKERS.md) separates original scope from optional extensions. Test files are in backend/tests unless specified.

| Spec and capability | Status | Evidence and limits |
|---|---|---|
| FR01 login, CSRF, wallet challenge, membership, invitation, bounded project roles | VERIFIED_COMPLETE | test_auth_api.py, test_workspace_api.py and test_work_items_api.py. Includes replay, wrong wallet, multiple guilds and no implicit admin access. |
| FR02 creation by contributor lead, fixed client and contributors, invited membership, tasks, progress, draft revisions and allocations | VERIFIED_COMPLETE | app/projects/router.py, test_workspace_api.py, test_work_items_api.py. Assignment and self-reported acceptance confer no payout rights. |
| Scenario A literal client as creator | OUT_OF_SCOPE | Spec 02 uses a contributor lead. G1. |
| Project activity and advisory closure requests | VERIFIED_COMPLETE | test_activity.py and test_browser_memory.py cover the feed, search, source navigation and read receipts. Terminal transitions require policy, G2. |
| FR03 version history, frozen manifest, unanimous signature, activation and replay protection | VERIFIED_COMPLETE | test_registry_e2e.py, test_agreement_api.py, AgreementRegistry tests and [archived live run](testing/AEVUM_LIVE_RESULTS.md). |
| FR04 client change requests, comments, proposal, contributor majority, unsigned revisions and funded pins | VERIFIED_COMPLETE | test_governance_lifecycle.py, test_work_items_api.py, test_payment_e2e.py. Majorities are advisory. Approval requires all party signatures to activate. |
| Prospective deadline and allocation amendments | VERIFIED_COMPLETE | test_payment_e2e.py exercises separate deadline-only and allocation branches. Funded M1 is protected. No recurring revenue engine. G4. |
| FR05 manual uploads, task, milestone, contributor, private snapshot, verified GitHub mapping, dedup and supersession | VERIFIED_COMPLETE | test_github_evidence.py and [live history](testing/GITHUB_LIVE_RESULTS.md). Current external availability is separate, G6. |
| FR06 scoped anchors and independent inclusion | VERIFIED_COMPLETE | test_payment_e2e.py, scripts/verify-evidence.mjs and [previous independent check](testing/github-anchor-independent.json). Inclusion does not prove authorship or quality. |
| FR07–08 token approvals, exact funding, evidence, independent acceptance, challenge, fixed claims | VERIFIED_COMPLETE | contracts/test/MilestoneEscrow.t.sol and prior canonical [receipts](testing/aevum-live.json). TC01–04 and TC07–12. |
| FR09 isolated disputes, bounded award, timeout, client refund and evidence export | VERIFIED_COMPLETE | test_payment_e2e.py, test_settlement_api.py and test_github_evidence.py. TC05–07, TC10–11. |
| Transaction intent idempotency, replacement, canonical confirmation, outage and fork recovery | VERIFIED_COMPLETE | test_settlement_api.py, test_transaction_replacement.py and test_reconciliation.py. Includes UTC replay regression and checkpoint safety. Real extension replacement remains G5. |
| FR10 responsive Modern Guild, role-dependent actions, retry and wallet states | PARTIALLY_IMPLEMENTED | [Earlier screen checks](testing/FRONTEND_RESULTS.md), new desktop, tablet and phone evidence. G5. |
| FR11 model-assisted suggestions with quotes, questions and human corrections | PARTIALLY_IMPLEMENTED | test_intelligence.py, test_browser_memory.py and test_remaining_security.py. Human review is required. G7. |
| Deterministic agreement memory and traceability | VERIFIED_COMPLETE | test_discussion_links.py, test_analysis_freshness.py and test_activity.py cover historical sources, task revisions and permissions. Legacy omissions remain G3. |
| FR12 discussion and in-app notifications | VERIFIED_COMPLETE | test_activity.py and test_browser_memory.py cover older issues, cursor pages, advisory actions, personal read state and authorized links. No external delivery. |
| FR13 other platforms, cross-chain, payment fees, fiat and commercial arbitration | NOT_IMPLEMENTED | Explicit P2 exclusions in 02. No MVP dependency or work planned. |
| Research promotion | RESEARCH_BLOCKED | [Method-specific gaps](REMAINING_RESEARCH_GAPS.md). |
| Hosted operations and live authorizations | EXTERNAL_DEPENDENCY_BLOCKED | [Release controls](RELEASE_READINESS.md). G6 and G8. |

## Remaining product decisions and work

| Gap and status | Cause and user impact | Next action | MVP impact |
|---|---|---|---|
| G1 OUT_OF_SCOPE | A creator is the contributor lead. | Keep the separate client role. | No. |
| G2 PARTIALLY_IMPLEMENTED | 04 lists ARCHIVED without transition authority. 05 prohibits cancelling funded projects. Users can request review and see terminal tranches but cannot terminate a project. | Define actor, prerequisites, handling of outstanding signatures and retention for archival or cancellation of unfunded drafts. Preserve all claims and evidence. | Blocks requested terminal lifecycle, not escrow. |
| G3 VERIFIED_WITH_LIMITS | 106 messages returned without duplicate keys. Older issues, selectors, activity, inbox and task snapshots are supported. Legacy overwrites cannot be recovered. | Keep legacy baselines labeled and measure query cost before large deployments. | No. |
| G4 VERIFIED_LOCAL | Signed v2 changes only the unfunded deadline. A funded rewrite is rejected. | Real extension signing needs separate authorization. | No for the original fixed tranche policy. |
| G5 PARTIALLY_IMPLEMENTED | Synthetic fixtures cannot establish physical extension approval, cancellation and fee replacement across every role. Full assistive technology and all screen states were not rerun. | Repeat TC19–21 with authorized test identities and real extension, then inspect focus and errors. | Blocks full browser sign-off. |
| G6 EXTERNAL_DEPENDENCY_BLOCKED | Live GitHub, SMTP and Aevum rely on external accounts and availability. Prior receipts do not establish present connectivity. | Revalidate installation and RPC on controlled release. Keep manual uploads available. Require separate authority for public writes. | Blocks fresh live demonstration only. |
| G7 RESEARCH_BLOCKED | RI-1 misses shared actions, corrections and counterevidence. | Keep advisory-only, preserve sources and follow the research gates. | No for manual workflows. |
| G8 EXTERNAL_DEPENDENCY_BLOCKED | CI restore covers 15 tables after 0017. Windows Compose engine unavailable. Hosting, alerting and off-host recovery are unverified. | Follow the release checklist on healthy storage. | Blocks hosted release. |
