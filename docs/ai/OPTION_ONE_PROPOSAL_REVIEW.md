# Option 1 — proposed new unfunded milestone

12 December 2026. **OWNER APPROVED FOR ADVISORY SUBMISSION ONLY; submitted OPEN.** Proposal `86f6ac18-b502-4884-a433-7923c40ee42e`, new unsigned milestone draft, zero votes/signatures/activation/funding. [Actual authenticated delegated-demo events](runs/option-one-governance.json). Owner explicitly approved the concrete terms below after reviewing this draft; individual participants have not accepted a financial commitment. The current signed/funded agreement remains authoritative. Values remain synthetic test terms, not effort/price estimates or independent participant preferences.

## Sources and semantic review

Actual prompt-14 analysis `7b7f3d0e-7600-41bf-8dbf-f5bc2d380b69` found the client request supported by discussion event 8 and outside the signed smoke-test deliverable. Owner-approved Lead event 9 rejects adding it to the funded milestone. Stored TOEG paths expose three contributor allocations, three existing tasks and their evidence links (nine paths). They establish dependency exposure, not skill, availability, extra workload or new compensation. Costs/schedule/consent remain unknown.

One additional actual Groq Free preparation call at source `c8056e2`, prompt 15: **3,817 input / 892 output tokens**, 13,343 wire bytes, 3,000ms provider latency. [Actual selected output and trace](runs/option-one-preparation.json); private input/output retained outside Git. No governance write or financial state change. The illustrative 2 tUSD8/date/allocation template was supplied **by the engineering agent for review**, not inferred by the model or approved by the owner.

Semantic review rejected these model suggestions:

- “Existing funded web onboarding components” / “Existing funded UI components”: unsupported by the signed smoke-test sources. Treat onboarding/calendar functionality as **new dependencies to verify**, not existing funded functionality.
- “Sign-off from resolver”: introduces an unsupported acceptance role. **Removed**; the existing Client acceptance/dispute/resolver rules remain unchanged.
- A five-participant user-testing report: extra proposed scope without availability/budget evidence. **Removed from the proposed mandatory criteria**; no participants or satisfaction results are invented.

The remaining curated draft below is an engineering proposal based on actual model assistance. Structural validation alone did not establish semantic correctness. The original model output is retained, not overwritten with the curated version.

## Concrete scope for review

New milestone only: **Mobile onboarding and in-app scheduling — synthetic governance demo**. Proposed ID `0x0202020202020202020202020202020202020202020202020202020202020202` (must recheck uniqueness before save). Responsive web prototypes within the existing Modern Guild identity; no native application, external calendar/OAuth, wallet, payment, AI or funded-milestone changes.

| Deliverable / suggested responsibility | Proposed acceptance criteria | Dependencies to resolve |
|---|---|---|
| Responsive onboarding — existing Team Lead `0afca39e-7c91-43b6-998b-bbb1dd2d837d` | Human-reviewed sequence and fields; complete/back/retry states; no lost entered values; 390/768/1440 layouts; keyboard labels/focus and automated WCAG A/AA checks | Client supplies/reviews fields, copy and necessary assets; existing auth APIs reviewed, no claim of existing onboarding |
| In-app scheduling — contributor `1c648f89-87e2-4e38-b434-dc307dab11c7` | Display/select/confirm a synthetic slot; persist UTC and display timezone explicitly; reject unauthorized/duplicate/conflicting requests; show loading/error/retry states; mobile and keyboard support | Define timezone, slot duration/ownership, collision policy and scheduling API; no external calendar grant assumed |
| Integration/accessibility verification — contributor `cd93ae57-40e0-4295-b23d-bf8d458060bb` | Functional browser E2E for onboarding/calendar; unauthorized and duplicate paths; documented manual keyboard check; CI and screenshots; no regression in existing settlement/evidence flow | First two deliverables and agreed API/schema contracts; contributor availability and Client review |

These assignments are suggestions to the **existing fixed parties**, not authenticated acceptance or a representation of their expertise. No existing task is overwritten. Client reviews each scoped tranche through existing services; resolver remains the bounded dispute role already signed.

## Financial and schedule placeholders

| Proposed term | Value requiring explicit review |
|---|---|
| New budget | **2.000000 tUSD8**, 2,000,000 integer units, official configured test token; no fiat price or effort estimate |
| Lead tranche | 0.800000 tUSD8 → `0x0f12709ae4bb04d12ff4a40d8832ccefac5a3ff9` |
| Calendar tranche | 0.500000 tUSD8 → `0x2cfa0c5219c3130e2b3e01b25cc89e13d8df057e` |
| Verification tranche | 0.700000 tUSD8 → `0xe59264f89ac10fa40e5e3e0aaf09e876014a6562` |
| Allocation sum | 800,000 + 500,000 + 700,000 = 2,000,000; no ongoing revenue/royalty share proposed |
| Submission deadline | **15 January 2027 23:59:00 UTC** = 16 January 2027 06:59 ICT; planning placeholder, not a model forecast |
| Review / challenge / resolution | 3,600 / 60 / 3,600 seconds; short **test** windows copied as an illustrative template, not production recommendations |
| Timeout fallback | 5,000 basis points per tranche; existing timeout semantics, not an AI award |
| Financial approval / funding | **None**. Preparing/saving a draft would not sign or fund it |

Existing version 1 and its manifest/terms, allocations, submissions, acceptances, payouts, refunds and evidence remain unchanged. Any later amendment uses the **previous active manifestHash** (D01), immutable candidate identity and existing all-party signature rules (C01). Shared funded prose is pinned. If new scope cannot coexist with the pinned shared scope, stop at the existing validation boundary for owner policy review; do not bypass or silently broaden it.

## Decision requested

Review/edit the scope, criteria, dependencies, roles, 2 tUSD8 test budget, allocation, deadline and timeout terms above. If approved **for an unfunded governance proposal only**, authorize the authenticated synthetic Team Lead to save the new milestone draft and submit the corresponding advisory proposal for review. That permission would still grant **no votes, other parties' preferences, signatures, activation, funding or transaction execution**. Those actions need separate, exact participant authorization. The executor approval covers only the already demonstrated isolated local claim, not this Aevum proposal.

Unresolved before a signed commitment: actual contributor acceptance/availability; Client confirmation of fields, timezone/slots/collision policy; feasibility and effort estimates; exact budget/date/timers; required all-party review. Silence is not consent. No governance events have been fabricated to close these gaps.
