# Baseline review · 18 December 2026

Commit 67dd351 on foundation/phase-0 matched origin with a clean working directory. The built Next frontend ran on loopback. The contributor session used the test bridge and isolated PostgreSQL. Client, resolver and signed-out states used deterministic intercepted requests. [Method and boundaries](BROWSER_QA_REPORT.md). The reference audit informed the three designers. No new authority follows from these recommendations.

| Screen / role | Severity | Observation and consequence | Change |
|---|---|---|---|
| [Landing](baseline/landing-1440.png) · new | Medium | The assembly metaphor precedes the actual service. A visitor has to read past it to understand the goal. | Name the agreement, delivery and payment steps up front. |
| [Dashboard](baseline/dashboard-390.png) · contributor | High | Three destinations appear under Needs attention even when a specific task is available. | Prioritize an assigned task and its coordination date. |
| [Project](baseline/work-1440.png) · lead | Medium | Controls are visually before the work they change, opposite DOM order. | Put records before authoring, align keyboard order. |
| [Task and milestone](baseline/work-768.png) · contributor | Medium | Two narrow panels compete for reading width. | Stack for tablets, retain task history. |
| [Agreements](baseline/agreement-1440.png) · parties | High | Governance wizard competes with current terms. Existing comparison omits allocations and due dates. | Lead with version, status and exact comparison. |
| [Intelligence](baseline/memory-390.png) · team | Medium | Provider availability comes after the conversation controls. | Announce manual mode next to the discussion. |
| [Evidence](baseline/proof-390.png) · client | High | A canonical payload carries most of the identification burden. | Label source, contributor, work and funding context separately. |
| [Escrow](baseline/escrow-1440.png) · team | High | Two failed reads occupy the screen. A user cannot rely on these balances. | Preserve explicit retry and unknown state. Add breakdown only for available records. |
| [Governance](baseline/agreement-768.png) · voters | High | Signing and authoring are close together without a concise explanation of authority. | Explain advisory vote versus activation. |
| [Resolution](baseline/resolver-1440.png) · resolver | High | Payee and amount alone can repeat across different milestones. | Include milestone, funding version, resolver window and payee. |
| [Activity](baseline/activity-768.png) · team | Medium | Filters and text compete across two columns. | Stack controls and timeline on tablet. |
| [Notifications](baseline/inbox-390.png) · participant | Medium | Personal and project context repeat before the list. | Compact the common header and preserve personal read controls. |
| [Client review](baseline/client-390.png) · client | High | The review control is available without a visible check of submission time and root. | Add contextual guidance, evidence route and require review metadata. |
| [Settings](baseline/settings-1440.png) · member | Medium | GitHub configuration precedes wallet setup visually. | Show identity first, retain private connection flow. |

Baseline captures use the original HUD and content. No new provider, on-chain signing or external records were used.
