# Owner decisions for GuildFlow · 18 December 2026

## Keep the contributor lead as creator (G1)

No action required for the original MVP. Specification 02 and app/projects/router.py bind the creator as a contributor. The client is a separate participant. Client initiation would need an invitation handoff to a distinct lead before roles freeze. It is a scope extension. No implicit dual role or alternate signing rule has been introduced.

## Decide who can archive (G2)

**Current behavior** — Participants may post completion or cancellation requests. An activity entry records the actor, time and agreement version. It changes no project status. Section 04 defines ARCHIVED but omits transition authority. Section 05 prohibits cancellation of funded work.

| Option | Effect | Required decision |
|---|---|---|
| Keep the current model | Terminal tranches remain visible. No archive or cancellation operation. | Default until a rule is approved. |
| Archive fully settled work | Read-only organization of completed projects. Preserve agreements, verification, receipts, evidence, audit access and reconciliation. | Decide required parties, explicit consent mechanism, treatment of unfunded future obligations, retention and recovery after a reorg. |
| Withdraw an untouched draft | Hide a draft while retaining its history. No refund operation. | Specify eligibility and actor. Resolve outstanding invitations, evidence, proposals and candidate signatures first. |

If adopting archival, require current canonical state, no pending transactions, zero outstanding entitlements, no open disputes and no unilateral release or refund. These are proposed safeguards, not implemented authority. Archiving must not suppress reads or recovery if a chain reorganization changes eligibility.

## Separate external gates

Physical wallet requests, new public-chain transactions, external disclosures, live OAuth changes and hosting still require specific authority. No decision here authorizes votes, signatures or spending. See [release blockers](RELEASE_BLOCKERS.md).
