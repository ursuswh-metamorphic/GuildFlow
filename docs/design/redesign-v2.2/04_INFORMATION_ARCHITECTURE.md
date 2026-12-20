# Information architecture | V2.2 design input

A3 reviewed the [V2.1 workspace](https://github.com/ursuswh-metamorphic/GuildFlow/blob/14a5d2dc400cad175926bb80b0085c712899fc29/apps/web/components/workspace.tsx) and [intelligence view](https://github.com/ursuswh-metamorphic/GuildFlow/blob/14a5d2dc400cad175926bb80b0085c712899fc29/apps/web/components/intelligence-workspace.tsx). These are proposals for testing. Implementation, completion and user response require separate evidence.

## Where people lose context

- At 390px the issue starts near y=474 in [V2.1](../redesign-v2.1/12_FINAL_INDEPENDENT_REVIEW.md). Before the decision a participant sees the project picker, role, active version, numeric chain, index block, shortcuts, title and topic links. On smaller widths each extra row competes with the request and applicable terms.
- The full menu exposes 11 sections to a client, 10 to a contributor and 8 to a resolver. The compact group duplicates 8, 7 and 5 respectively. It also preserved direct access in the [paired exercise](../redesign-v2.1/10_BENCHMARK_RESULTS.md). Replacing it with a menu alone would reintroduce 18 taps for those three smaller widths. Keep the frequent tasks reachable. Collapse healthy read metadata before removing shortcuts.
- The [earlier section map](../redesign-v2/06_INFORMATION_ARCHITECTURE.md) remains useful. The main transition in navigate clears the discussion thread and resets scroll and focus. A user reading an uncertainty should be able to inspect its quote and return to the draft without leaving the issue. Same-page disclosure or focusable jumps preserve the work context. Project change must clear it.
- Home prioritizes loaded submitted shares for clients and assigned open tasks for contributors. These are partial lists. Separate unavailable, still loading, no records yet and no matches in loaded pages. Never imply that nothing remains to do on a failed or paginated read.
- The escrow heading looks up a milestone title by ID among authoring records. A later revision can make that heading disagree with the funded version. Prefer the matching funded manifest title. If unloaded, show the funded ID and version and say which criteria are missing.

## Navigation and priority by decision

Use the role already granted by the project. Role descriptions in onboarding can explain jobs. They cannot assign permissions. The team lead is a project capability layered on party membership.

| Context | First useful information | Next action and secondary detail |
|---|---|---|
| Visitor or new account | Change request, agreed work and individual payout example. Test assets warning. | Request sign-in, handle expiry, then choose an existing project or open setup for membership, invitation and wallet binding. |
| Client | Submitted work, recipient, review deadline and affected amount | Read funded criteria and evidence. Prepare acceptance or inspect dispute options. Keep the exact share in confirmation. |
| Contributor | Next assigned obligation, date and applicable share | Record work against the task, inspect proof, request acceptance through the permitted path, follow pending, disputed or paid share. |
| Lead | Unassigned obligations, changed scope and missing signatures | Coordinate assignments or draft terms if authorized. A lead has no unilateral settlement or activation power. |
| Resolver | Open case, affected recipient, amount and remaining decision window | Inspect funding version, statements, evidence and consequences, review the document and explicitly request preparation. No unrelated acceptance action. |
| Any participant | Current project and role, readable status, changed or missing data | Retain authorized activity, notifications and integration settings in the full menu. Show retry beside failed data. |

## From issue to decision

1. Begin with the selected issue and the attributed request. Separate a participant's words from a model's interpretation. When there is no issue, show choose or create before analysis settings.
2. Pair the candidate requirement with its available quote, source and active scope. State any reported ambiguity or dependency. Do not infer disagreement from missing data. Keep the model trace, raw links and context diagnostics in details.
3. Offer the smallest reversible action. Edit an unsent question, inspect evidence, or record a correction. Clarification does not grant approval. A human review of wording is separate from proposal voting, signature and activation. If advice is old or unverifiable, keep history readable and point to manual discussion.
4. Compare explicit additions, edits and removals before the full text. Show before and after dates, amounts and recipients. A proposal omitting a field leaves it unchanged. Keep the active version and funding version visible together where they differ.

## Disclosure and language

| Technical term | Primary wording | Keep available |
|---|---|---|
| Chain ID, block, index | Last checked status. Show any stale or unavailable warning immediately. | Chain, block and reconciliation details. Exact network at signing. |
| Tranche | Contributor share | Full recipient, budget, token, exact amounts and signed fallback. |
| SOURCE_VERIFIED | Source checked. Work still needs review. | Source type, capture, root, hash, revision and acceptance fact separately. |
| SIGNING | Awaiting signatures | Required participants, missing signatures, deadline and exact typed terms. |
| SUPERSEDED | Earlier agreement | Eligible funded obligations may still refer to it. |
| Tx intent | Review transaction | Exact action, sender, contract, recipients, amounts and network before confirmation. Distinguish preparation, broadcast and confirmed result. |

## Comparison to run

Compare a compact context row with all frequent destinations against a focused task strip plus full menu. For each role record initial actionable control position, maximum scroll, interactions including recovery and lost drafts. Recheck the six historic paired reads separately from writes. On 320–430px simulate a shortened viewport, inspect focus during typing, then close detail and verify return focus. Avoid a sticky footer covering form fields. If a shorter header hides network failure or an extra menu step erases savings, reject that variant.

Grounding: [product](../../01_PRODUCT_SPEC.md), [architecture](../../03_SYSTEM_ARCHITECTURE.md), [agreement rules](../../05_AGREEMENT_GOVERNANCE.md), [evidence](../../06_EVIDENCE_PROTOCOL.md), [UI](../../09_UI_UX_SPEC.md) and [prior action-first decision](../astryx/WINNING_DESIGN_DECISION.md).
