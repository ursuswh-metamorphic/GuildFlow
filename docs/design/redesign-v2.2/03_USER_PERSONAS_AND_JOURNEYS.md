# Four decisions that span the project

A1 product review. These are task-based personas and test hypotheses derived from the V2.1 source at 14a5d2d. No interviews or execution results are implied. Use the [original problem](../../01_PRODUCT_SPEC.md), [actors and demo](../../02_MVP_REQUIREMENTS.md), [V2 handoffs](../redesign-v2/05_USER_JOURNEY_MAP.md) and [V2.1 continuation](../redesign-v2.1/14_CONTINUATION_CHECKPOINT.md) together.

| Person | Job and trigger | First useful information | Evidence of success |
|---|---|---|---|
| Client | A delivery arrives after an expanded request. Decide what can be accepted now. | Named milestone, recipient, submitted amount, review end and the acceptance test in the funded version. | Can identify the applicable version and explain who remains unpaid when one share is challenged. |
| Contributor | A new request conflicts with the deadline. Establish what to deliver and what compensation remains conditional. | My assigned work, deadline and fixed share. Show the request beside its source and signed obligation. | Can clarify a missing field, attach the right delivery, then distinguish awaiting review from claimable or paid. |
| Team lead | A project starts or the scope changes. Get the right people to agree. | Missing participants, unallocated budget, changed terms and outstanding signatures. | Can find a missing signer and isolate a prospective change without editing a funded milestone. Lead is a contributor and has no treasury override. |
| Resolver | A dispute arrives while another version is active. Make a bounded decision using the applicable record. | Time left, affected share, funding version, competing statements and evidence gaps. | Can name both recipients, account for every unit and stop at review without affecting another share. |

## Lifecycle and recovery

1. **Enter.** Explain the project with a changed request and a disputed share. Role examples are educational. Authenticate by email and recover expired tokens. Show an empty workspace separately from a denied or still-loading project. A guild invitation and a project invitation grant different access. A project participant binds the correct wallet when required. Neither joining nor binding constitutes signing.
2. **Assemble.** The lead starts a project with their bound wallet. Invite the client, fellow contributors and separate resolver. Explain who is missing before asking for milestone amounts. Map each task to a milestone and criteria. Check due dates, allocations, windows and fallback in a readable candidate before freezing it. Keep the draft distinct from the active agreement.
3. **Agree and fund.** Every fixed party, including the resolver, signs. A fully signed candidate still requires activation. Show token approval separately from the client funding the specific milestone. Preserve its funding version as a permanent reference. A failed or unverified read cannot establish a zero balance.
4. **Negotiate.** If the client requests CSV in addition to signed PDF, show the original request, current text and unanswered question. Do not infer that a feature is included just because it was discussed. With optional analysis disabled, keep discussion and saved sources available. A wording correction or favorable vote does not amend the agreement. Compare any prospective proposal against its base and require the established signing and activation path.
5. **Deliver.** The contributor records a PR or upload against the task. Separate account matching from authorship, proof of inclusion, suitability and client acceptance. Inspect unmatched or contradictory records. For the contractual submission the payee needs the eligible anchored root. Saving an upload alone does not start the review clock.
6. **Review.** Match the submission to the funded criteria and recipient. Explain incomplete records before disabling acceptance. Identify the review deadline and challenge window separately. A timeout can produce acceptance without an explicit client action. Never label that as manual approval.
7. **Resolve.** Identify the disputed share, find its version and signed criteria, compare accounts, inspect citations and gaps, then explain the effect of the entered award on both recipients. Prepare the reviewed commitment with explicit confirmation. No preset split. The signed timeout fallback and a human decision must remain distinguishable.
8. **Reconcile.** Show the claim step separately from an acceptance or decision. Read paid, returned and outstanding amounts per share from confirmed records. Keep pending, reverted or unverifiable transactions distinct. Provide a path back through activity, evidence and the private case export. Respect archival and access restrictions.

## Priorities for integrated testing

| V2.1 source observation | Risk and suggested comparison |
|---|---|
| [Workspace](../../../apps/web/components/workspace.tsx) builds contributor delivery suggestions without checking whether the project is still a draft. | High confusion for a new lead. Compare a roster and terms action with generic preparation of delivery. Verify a contributor with an assigned task still sees it. |
| The settlement screen gets a milestone title from the editable milestone collection while the funding version comes from the ledger. | High misidentification risk. Test identical IDs with different titles across versions. Prefer the funded manifest title and display missing context explicitly. Preserve the ID for verification. |
| [Discussion](../../../apps/web/components/intelligence-workspace.tsx) links questions to an analysis section, which may contain multiple candidates. | Medium source confusion. Compare the general jump with direct navigation to the relevant recorded excerpt where the runtime actually supplies that relationship. Never manufacture a link for a general question. |
| [Case fields](../../../apps/web/components/case-fields.tsx) show project evidence plus a manual fallback. | Medium citation error. Test similarly named records across milestones and the absence of an opposing account. Inspect the saved list before proceeding. |

## Uncoached prompts for independent testing

Ask for a decision first. Record first action, error and explanation before revealing any instructions. Keep this answer key away from the simulated participant.

- Client: Which work can you accept today and which payment is on hold?
- Contributor: Someone asked for another file format. What must you deliver now? What could you ask without agreeing?
- Lead: The team voted in favor. What would make this change effective? What cannot change?
- Resolver: Which terms apply to this dispute? What would each person receive, and what has actually happened?

Score explanations against [governance](../../05_AGREEMENT_GOVERNANCE.md), [evidence](../../06_EVIDENCE_PROTOCOL.md), [escrow](../../07_SMART_CONTRACT_SPEC.md) and the [security boundaries](../../10_SECURITY_SPEC.md). Record inability to determine an answer from missing data separately from an incorrect assumption. Never treat successful scripted clicks as a comprehension measure.
