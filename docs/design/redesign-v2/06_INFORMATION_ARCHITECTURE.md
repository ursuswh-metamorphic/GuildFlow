# Information architecture · 18 December 2026

The user's question determines the entry point. A client asks what needs acceptance, a contributor asks what to deliver next, and a resolver asks which share is contested. Give each a role-specific first action and let all authorized participants trace the same records.

## Navigation map

These are logical sections within [the Next workspace](../../../apps/web/components/workspace.tsx). The route table in [09](../../09_UI_UX_SPEC.md) describes product goals. This map makes no promise that those paths are individually addressable. The current activity hash can open a record or discussion. Ordinary section changes use component state.

| Destination | Audience | First read | Details or next destination |
|---|---|---|---|
| Public entry and sign-in | Visitor | Purpose, test environment, email and one-time credential | Request a new link or complete sign-in |
| Workspace | Signed-in participant | Project, role, active terms, read status, one next decision and reconciled funds when available | Open the assigned task, a submitted share or a case. Without a project, enter setup |
| Project & milestones | Client and contributor | Milestone, assignment, deadline, acceptance criteria | Inspect task history, coordination update or delivery |
| Agreement center | Project parties | Active version, proposed change, signing status and funded lock | Compare versions, inspect allocations and exact manifest, then review an authorized action |
| Agreement intelligence | Project parties | Discussion, attributed request, analysis availability, currency of the result | Read source excerpt, record correction or inspect a signed criterion |
| Evidence center | Project parties | Delivery, source and acceptance as separate facts | Check task, milestone, funding version, authorized snapshot, batch and proof |
| Escrow ledger | Client and contributor | Funded milestone, recipient, allocation, status, paid and refunded | Open the exact action and wallet review appropriate to role and state |
| Client acceptance | Client only | Submitted recipient, amount, deadline, evidence and signed criterion | Inspect before preparing acceptance. Provide a path to a dispute where permitted |
| Resolution file | Project parties, prioritized for resolver | Affected share, deadline, fallback and both accounts | Check evidence and terms. Only the named resolver has the bounded award action before expiry |
| Activity | Project parties | Project events with filters | Follow the original record or discussion |
| Notifications | Signed-in user | Personal updates and read state | Open record or mark read within personal scope |
| Settings & integrations | Signed-in user | Session, wallet network and guild membership | Bind a wallet, accept an invitation, create a project or authorize a repository within permitted scope |

Keep high-frequency project work together ahead of activity and settings. Put the resolution file immediately after the resolver's workspace. Hide unrelated work and payment controls for that role. Navigation visibility does not grant or enforce rights. Preserve server checks and give a clear access state when a selected section becomes unavailable.

## What belongs together

- **Scope** connects authenticated discussion → proposed requirement → source → human review → amendment → fully signed and activated version. Every step retains its own state. Keep conflicts and missing information near the requirement. Do not speculate about RI-2 output.
- **Delivery** connects an assignment and criterion to the source record, immutable batch, submitted root and the client's independent review. A verification result must name the check performed. Keep the original record reachable after a correction.
- **Money** connects the milestone's funding version, payee, allocation and signed times to one share. Show confirmed paid, refunded and outstanding amounts together. Label disputes as part of outstanding. Keep the exact recipient and amount visible before wallet confirmation.
- **Exception** connects a dispute to the specific share, reason if recorded, evidence from both sides, deadline and fallback. Preserve unknowns. A hash alone cannot reconstruct an account.

## Interaction contract for review

| Situation | Expected response |
|---|---|
| A new section opens | Focus the main area, close mobile navigation and start at the heading. Escape from an open menu returns to its trigger. |
| A participant switches projects | Clear previous reviews and wallet preparations. Keep project context readable outside narrow selectors. Wait for authorization and refreshed data. |
| Data is partial, stale or unavailable | Label the loaded scope. Separate a failed request, an empty result and a stale record. Provide retry without creating a new financial action. |
| Analysis is disabled | Allow discussion, saved source inspection and human review within existing permissions. Distinguish the saved job from current provider availability. |
| A dialog interrupts work | Identify what is being reviewed, preserve full values, support dismissal and return focus. Navigation alone cannot submit a signature. |
| A long address or value exceeds the column | Reflow to a stacked record and preserve exact characters. A legend, pattern or status word must remain understandable without color. |

Use [the journey map](05_USER_JOURNEY_MAP.md) to follow cross-section handoffs and [the final QA report](09_FINAL_QA_REPORT.md) to determine observed coverage. This interaction contract is a review target, not a pass certificate.
