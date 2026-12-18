# GuildFlow product completion matrix · 18 December 2026

Audited against specs 01–13, especially 02 and 05–07, 10 and 11. Evidence starts at 3e1a457 and includes the changes through d4045ac. Test names below are under backend/tests unless specified. [Run ledger and scenarios](E2E_VERIFICATION_REPORT.md) distinguish execution dates and fixtures. Verified means the named behavior was exercised in the stated environment. A component pass does not certify all wallet providers, production infrastructure or research quality.

| Spec and capability | Status | Evidence and limits |
|---|---|---|
| FR01 login, CSRF, wallet challenge, membership, invitation, bounded project roles | VERIFIED_COMPLETE | test_auth_api.py, test_workspace_api.py and test_work_items_api.py. Includes replay, wrong wallet, multiple guilds and no implicit admin access. |
| FR02 creation by contributor lead, fixed client and contributors, invited membership, tasks, progress, draft revisions and allocations | VERIFIED_COMPLETE | app/projects/router.py, test_workspace_api.py, test_work_items_api.py. Assignment and self-reported acceptance confer no payout rights. |
| Scenario A literal client as creator | NOT_IMPLEMENTED | Creator is the lead contributor. See G1. |
| Project activity and completion/cancellation | PARTIALLY_IMPLEMENTED | test_discussion_links.py and test_browser_memory.py cover issue history and advisory requests. G2–3. |
| FR03 version history, frozen manifest, unanimous signature, activation and replay protection | VERIFIED_COMPLETE | test_registry_e2e.py, test_agreement_api.py, AgreementRegistry tests and [archived live run](testing/AEVUM_LIVE_RESULTS.md). |
| FR04 client change requests, comments, proposal, contributor majority, unsigned revisions and funded pins | VERIFIED_COMPLETE | test_governance_lifecycle.py, test_work_items_api.py, test_payment_e2e.py. Majorities are advisory. Approval requires all party signatures to activate. |
| Deadline, compensation and revenue edits | IMPLEMENTED_BUT_UNVERIFIED | Prospective milestone terms support submission deadlines, fixed budgets and contributor allocations. G4. |
| FR05 manual uploads, task, milestone, contributor, private snapshot, verified GitHub mapping, dedup and supersession | VERIFIED_COMPLETE | test_github_evidence.py and [live history](testing/GITHUB_LIVE_RESULTS.md). Current external availability is separate, G6. |
| FR06 scoped anchors and independent inclusion | VERIFIED_COMPLETE | test_payment_e2e.py, scripts/verify-evidence.mjs and [previous independent check](testing/github-anchor-independent.json). Inclusion does not prove authorship or quality. |
| FR07–08 token approvals, exact funding, evidence, independent acceptance, challenge, fixed claims | VERIFIED_COMPLETE | contracts/test/MilestoneEscrow.t.sol and prior canonical [receipts](testing/aevum-live.json). TC01–04 and TC07–12. |
| FR09 isolated disputes, bounded award, timeout, client refund and evidence export | VERIFIED_COMPLETE | test_payment_e2e.py, test_settlement_api.py and test_github_evidence.py. TC05–07, TC10–11. |
| Transaction intent idempotency, replacement, canonical confirmation, outage and fork recovery | VERIFIED_COMPLETE | test_settlement_api.py, test_transaction_replacement.py and test_reconciliation.py. Includes UTC replay regression and checkpoint safety. Real extension replacement remains G5. |
| FR10 responsive Modern Guild, role-dependent actions, retry and wallet states | PARTIALLY_IMPLEMENTED | [Earlier screen checks](testing/FRONTEND_RESULTS.md), new desktop, tablet and phone evidence. G5. |
| FR11 model-assisted suggestions with quotes, questions and human corrections | PARTIALLY_IMPLEMENTED | test_intelligence.py, test_browser_memory.py and test_remaining_security.py. Human review is required. G7. |
| Deterministic agreement memory, project pointers, older version detection, retrieval and correction history | VERIFIED_COMPLETE | test_discussion_links.py and test_analysis_freshness.py. Source retrieval stays permissioned. History limits and first-page selection are G3. |
| FR12 discussion and notifications | PARTIALLY_IMPLEMENTED | Project issues and manual review work with provider disabled. No general notification inbox, G3. |
| FR13 other platforms, cross-chain, payment fees, fiat and commercial arbitration | NOT_IMPLEMENTED | Explicit P2 exclusions in 02. No MVP dependency or work planned. |
| Research promotion | RESEARCH_BLOCKED | [Method-specific gaps](REMAINING_RESEARCH_GAPS.md). |
| Hosted operations and live authorizations | EXTERNAL_DEPENDENCY_BLOCKED | [Release controls](RELEASE_READINESS.md). G6 and G8. |

## Remaining product decisions and work

| Gap and status | Cause and user impact | Next action | MVP impact |
|---|---|---|---|
| G1 NOT_IMPLEMENTED | Project creation binds the creator as lead contributor in app/projects/router.py. A single identity cannot also be the distinct client specified in 02. | Keep lead creation and client participation. Require a policy decision on a separate client-initiated invitation before adding it. | Blocks literal A, not baseline 02. |
| G2 PARTIALLY_IMPLEMENTED | 04 lists ARCHIVED without transition authority. 05 prohibits cancelling funded projects. Users can request review and see terminal tranches but cannot terminate a project. | Define actor, prerequisites, handling of outstanding signatures and retention for archival or cancellation of unfunded drafts. Preserve all claims and evidence. | Blocks requested terminal lifecycle, not escrow. |
| G3 PARTIALLY_IMPLEMENTED | Discussion is capped at 100 events and 30 issues. The picker uses loaded records, tasks may change title, and activity is spread across ledger, agreements and discussion. | Add paged search, task revision history and a unified feed before larger teams. Define notification channels before sending anything. | No for bounded demo. |
| G4 IMPLEMENTED_BUT_UNVERIFIED | Unfunded reallocation is exercised in Anvil. No dedicated browser journey for deadline-only amendments. No recurring revenue formula exists in 05–07. | Exercise a deadline-only revision in wallet QA. Treat any recurring revenue distribution as a separate policy decision. | No for fixed tranches. |
| G5 PARTIALLY_IMPLEMENTED | Synthetic fixtures cannot establish physical extension approval, cancellation and fee replacement across every role. Full assistive technology and all screen states were not rerun. | Repeat TC19–21 with authorized test identities and real extension, then inspect focus and errors. | Blocks full browser sign-off. |
| G6 EXTERNAL_DEPENDENCY_BLOCKED | Live GitHub, SMTP and Aevum rely on external accounts and availability. Prior receipts do not establish present connectivity. | Revalidate installation and RPC on controlled release. Keep manual uploads available. Require separate authority for public writes. | Blocks fresh live demonstration only. |
| G7 RESEARCH_BLOCKED | RI-1 misses shared actions, corrections and counterevidence. | Keep advisory-only, preserve sources and follow the research gates. | No for manual workflows. |
| G8 EXTERNAL_DEPENDENCY_BLOCKED | No authorized hosting target, managed secrets, alert delivery or off-host recovery drill. | Follow release checklist. | Blocks hosted release. |
