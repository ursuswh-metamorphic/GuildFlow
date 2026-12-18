# A · A guided review that keeps its object

Adapt [V2 personas](../../../redesign-v2/01_PRODUCT_UX_RESEARCH.md) and [agreement governance](../../../../05_AGREEMENT_GOVERNANCE.md). These are product hypotheses. No interviews. In V2 workspace.tsx the priority passes a destination, losing the record identity. Retain a short role route with one visible M1 context, freely selectable steps, a persistent disputed subset and an explicit next step. Advancing means reading, never approval.

- Client needs to compare evidence against the funded terms before acting on a separate submission. Keep the blocked state and exact amount at the end.
- Contributor needs to explain a possibly omitted field without rewriting the submission. Explain the role of a separate statement.
- Resolver needs to bound the decision and weigh both accounts before considering the decision limits. A missing clock blocks action.

Trade-off. Linear order helps occasional users but could slow experts. Let them jump. Do not carry a selected record into another project. A production handoff must recheck identity, funding version, recipient and freshness. Prototype is local, synthetic and read-only, with no persistence, actual attachments, signature or deadline validation.

## Cross-concept review

Keep A’s object-bound route because a client returning from evidence needs the original submission, independent of which conversation was most recent. B’s source thread better supports adjacent corrections and offline discussion. After adding a note, the thread reports outdated advice but a contributor still needs to know which funded criterion the note affects. Medium risk of conflating project intent and the current decision. Offer a return to the exact M1 record, at the cost of another link. C’s worksheet better previews both recipients and handles expiry. On a narrow screen the reviewer may have to scroll back from the award to the parties’ accounts. Medium risk of losing the funding version while rechecking a statement. Repeat the case key in the preview or provide a jump link. Keep C’s exact amount preview only when confirmed state allows it. Never invent an initial award.

Revision removed the illustrative equal split even when jumping straight to Impact. Chain time is unavailable, so the prototype shows bounds only. Initial page load and role selection no longer steal focus. Next and step jumps move focus to a visibly outlined heading, followed by the disclosure in keyboard order. On local Chrome at 320, 390, 768, 1024 and 1440px all three roles passed direct step jumps (3, 1, 2, 1), heading focus, Tab to summary, Enter advance, final status, absence of the prior amount and document width checks. Updated both screenshots. No screen reader, physical device or human comprehension test.
