# Product polish and acceptance · 18 December 2026

The starting checkout and origin both pointed to e843137 on foundation/phase-0. [Baseline CI](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/50224429480) succeeded. The [acceptance ledger](FINAL_PRODUCT_ACCEPTANCE.md) separates the previous checkpoint, this sprint and remaining [release gates](RELEASE_BLOCKERS.md). No public deployment, live GitHub callback, Groq inference or participant action on the owner installation was performed.

## Human workflow

1. A contributor lead creates the project and invites its parties. A pending invitation appears for its email recipient without exposing a bearer token. The recipient still needs the private acceptance link.
2. Use Project & milestones to author tasks. Coordination dates are distinct from signed submission deadlines. Expand Task history to see revision, actor, time, prior assignee, title, description, criteria, status and date. The milestone association stays fixed. Create a different task for a different milestone.
3. Open Activity and filter by type, actor, entity, text or inclusive UTC dates. Search uses task titles, milestone titles, evidence summaries, proposal rationales, issues, discussion text and record identifiers. Earlier revisions can match. Record links resolve through authorized API reads. Choose Open discussion on an old issue to continue it. Use More records for selection to fetch later pages for agreement, proposal and evidence pickers.
4. Review the captured source of a suggestion, including its original task text if cited. A historical statement keeps its original meaning even after a new review. Corrections remain advisory. With no provider, open an issue and proceed through Agreement center without analysis.
5. Notifications lists assignments, invitations, open votes, signature requests and project updates. Mark a single item or the visible page read. A read receipt neither signs nor accepts a deliverable. Confirm actual state in the authoritative workflow before acting.
6. In the existing settlement path, verify independent proof inclusion, check the funding version, wait for challenge windows and reconcile confirmed balances. A project completion request never substitutes for these checks.

## Implementation and limits

- Revision 0017 builds a read-only PostgreSQL view over the source tables. Creation times stay attached to their source. Agreement and proposal status are explicitly current projections. Confirmed non-orphaned chain logs carry an observation date when recorded after migration. No synthetic transaction timestamp, signer, approval or lifecycle event is invented.
- A trigger snapshots each task revision in the mutation transaction. Authorization still checks the lead, assignee, signed milestone and project version. Old tasks have one legacy baseline with unknown actor and time. Evidence and linked messages created after migration record the task revision separately from the canonical evidence hash. Superseded records remain readable. Existing votes contribute the last stored observation only. New changes append history.
- The feed uses descending time plus a unique event key. A cursor is looked up inside the authorized filtered result. Foreign cursors cannot import other records. Missing cursors yield an empty page, so refresh after a reorg or a resolved inbox action. Invitations use recipient email. Other notifications depend on current project participation and applicable role or action. Read receipts use a recipient and key pair, validated in one batch, with conflict-safe retries.
- Discussion writes no longer stop after 30 issues or 100 events. The API keeps bounded pages, a sequence watermark and an optional issue filter. Older pages use the oldest loaded sequence. Feed search can reopen issues outside the recent selector. Model context limits remain enforced, including the original bounded source count. Oversized requests may abstain. No search is sent to an AI provider.
- Modern Guild retains its typography, artwork and colors. After inspecting desktop captures, the wider column now contains the timeline. Keyboard links are underlined, controls wrap on narrow screens and transaction states remain separate from advisory records. Numeric and identity restrictions remain server-enforced.
- The prior design gate remains authoritative. This sprint used only generic pattern lookups for activity and inbox navigation. It did not derive a new design direction or transmit project data for design research.

## Review materials

| Screen | 390 | 768 | 1440 |
|---|---|---|---|
| activity | [390](testing/activity-390.png) | [768](testing/activity-768.png) | [1440](testing/activity-1440.png) |
| inbox | [390](testing/inbox-390.png) | [768](testing/inbox-768.png) | [1440](testing/inbox-1440.png) |
| dashboard | [390](testing/polish/dashboard-390.png) | [768](testing/polish/dashboard-768.png) | [1440](testing/polish/dashboard-1440.png) |
| work | [390](testing/polish/work-390.png) | [768](testing/polish/work-768.png) | [1440](testing/polish/work-1440.png) |
| agreement | [390](testing/polish/agreement-390.png) | [768](testing/polish/agreement-768.png) | [1440](testing/polish/agreement-1440.png) |
| memory | [390](testing/polish/memory-390.png) | [768](testing/polish/memory-768.png) | [1440](testing/polish/memory-1440.png) |
| evidence | [390](testing/polish/evidence-390.png) | [768](testing/polish/evidence-768.png) | [1440](testing/polish/evidence-1440.png) |
| escrow | [390](testing/polish/escrow-390.png) | [768](testing/polish/escrow-768.png) | [1440](testing/polish/escrow-1440.png) |
| dispute | [390](testing/polish/dispute-390.png) | [768](testing/polish/dispute-768.png) | [1440](testing/polish/dispute-1440.png) |

Screenshots are synthetic browser fixtures. The escrow fixture intentionally has no verifiable RPC projection and shows the recovery path. Successful economic outcomes must be read from the Anvil and historical on-chain evidence. The browser bridge does not exercise real wallet popups, live OAuth, TLS ingress or manual assistive technology.
