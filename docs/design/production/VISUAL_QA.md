# Modern Guild application review · 29 November 2026

The owner-selected assembly prototype is the visual reference. Root [DESIGN.md](../../../DESIGN.md) records the approved system. The Next.js application uses the same original canvas survey illustration, Barlow Condensed headings, DM Sans reading text, dark blue surfaces, citron actions, square panels, compact rail and responsive menu.

## Visual comparison and refinement

Compared the [approved workspace](../v2/qa/screens/assembly-workspace-1440.jpg) with the [application workspace](workspace-1440.png), [tablet](workspace-768.png) and [mobile](workspace-390.png). The project selector and real authenticated identity add navigation context. Empty records and unavailable chain state replace the prototype's fixture content.

The first application pass preserved a gallery rule that hid the mobile navigation footer. Sign-out is now available in settings and the expanded menu. The public sign-in forms also inherited the reversed decision column. They now follow the intended reading order. The next screenshot pass showed a long real project name made the mobile cover taller than the short prototype title. Reduced mobile display size, shorter cover copy and tighter selector spacing retain the full project name.

The resolver check caught generic project navigation appearing while its role was loading. Pending project reads now show Workspace and Settings until the scoped role is known. Unauthorized project sections also render an access state. Server authorization remains authoritative.

## Actual browser coverage

The responsive browser check creates a synthetic user through real SMTP delivery, signs and verifies an actual wallet challenge, creates a guild and project, and captures 24 default screenshots at 1440×900, 768×1024 and 390×844. It verifies horizontal geometry, session reload and sign-out. Screenshots are full-page, so their heights may exceed the viewport.

The Anvil check uses four ephemeral synthetic wallet accounts and actual FastAPI, PostgreSQL, Mailpit and deployed local contracts. Browser interactions cover agreement signing with independent commitment recomputation, activation, proof verification and client acceptance. Fixture provisioning and the remaining settlement operations use the same authenticated API and actual signed Anvil transactions. Resolver navigation is scoped to the assigned project role.

A separate fault-injection check delays and rejects the session read. [Loading](session-loading.png) and [failure](session-error.png) keep wallet actions unavailable. Reload after removing the injected failure recovers the sign-in screen. The [empty evidence center](evidence-center-390.png) comes from an actual empty project.

The landing accessibility scan using axe WCAG A/AA and WCAG 2.1 AA tags returned zero violations and 22 passed rules. Keyboard activation of the skip link reached main content. Native dialogs provide Escape and focus restoration. This scan covers the landing/sign-in surface. Other authenticated screens, physical assistive technology and wallet extension interfaces require wider accessibility evaluation.

## Reproduction

Run the commands in [frontend verification](../../testing/FRONTEND_RESULTS.md). The browser tests expect the application at http://localhost:3000, API configured for that exact origin, local Mailpit at port 18025 and Anvil at port 8545. Synthetic records and mock-token operations stay on chain 31337. Browser wallet adapters sign real test messages and transactions with ephemeral keys in the test process.

Live GitHub authorization and an Aevum deployment require the operator's credentials and authorization. Browser tests do not establish those external integrations. A passing build and these screenshots provide implementation evidence; they do not establish a security audit or universal accessibility conformance.

## Final recorded-case and confirmation checks

The [recorded resolver case](resolver-chain-1440.png), [tablet](resolver-chain-768.png) and [phone](resolver-chain-390.png) were captured after correcting the UUID serialization failure found in the [retained error capture](resolver-read-before-fix.png). The final refinement puts the paid/refunded summary in the reading surface and moves canonical chain data into disclosure. Only an eligible share can be selected for a new case statement or resolver award.

The [desktop wallet review](payment-review-1440.png), [tablet](payment-review-768.png) and [phone](payment-review-390.png) expose the exact commitment before expandable request details. Request recovery correctly retains CONFIRMED status and offers receipt checking. On mobile the review scrolls inside the native dialog and Escape closes it. The tested request is an actual local acceptance receipt.

The final evidence set has 34 PNGs. The standard responsive suite was repeated against the Linux production container after its rebuild, with zero page exceptions or horizontal overflow. The browser test wallet is explicitly a synthetic adapter signing real local transactions.
