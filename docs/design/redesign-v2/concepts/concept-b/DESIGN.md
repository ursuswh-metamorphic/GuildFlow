# Shift book · Concept B

[Open prototype](index.html) · [Desktop](home-1440.jpg) · [Phone](home-390.jpg)

## Why this direction
The Astryx dispatch board puts role priorities and money together. An inspection of dispatch.tsx and the Astryx audit suggests two risks when a person follows a task into another section. They may lose sight of the funding version or read a verified submission as accepted. The same allocation receipt stays with the reader on each screen. The heading names the decision. A linked list lets the reader follow the case by subject. These are design hypotheses, with no user study.

Horizontal project navigation stays visible in two rows on phones. Related work connects one subject to another without returning to the dashboard. A dedicated role preview changes the starting brief only. A real deployment must render only authorized routes. The client inspects the submitted PR and checks v2. The contributor reads the request in context before editing. The resolver inspects the affected share and discovers why timing and fallback checks block a ruling.

| Need | First fact | Reveal | Boundary |
| --- | --- | --- | --- |
| Client onboarding | Assigned project | Milestone then source | Sign in and project access precede this prototype |
| Scope and negotiation | Active v2 | Compare proposed v3 and read Lin’s words | Votes cannot activate a proposal |
| Milestone coordination | Submitted work | Open tasks and rework | Supersede evidence |
| Evidence review | Verified source, pending acceptance | Check inclusion status | An unchecked proof carries no quality claim |
| Escrow and resolution | Outstanding includes the dispute | Inspect limits and return to terms | Missing deadline blocks action |

## Visual language
Warm paper #f7f5ec, ink #1c2928, citron #dcff58 and oxidized orange #95411f. Citron designates the active brief, never approval. Bold tightly tracked Arial anchors the page. Consolas labels are reserved for indexes. One original exploded block print reinterprets the survey motif as a project identifier, independent of quantities. A separate amount stripe uses 40%, 50%, 10% of the synthetic budget, with hatching for the dispute and an exact text equivalent. No motion required. Two columns above 850px. Buttons at least 44px tall. Each brief expands inline.

Reference checks through the design connectors returned a Linear initiative detail with tabs (Refcat metadata), [Later](https://later.com/) via Inspo, and the Fernway project tracker from [UI by Made Good Designs](https://madegooddesigns.com/inspiration/ui). The tracker description suggested keeping a separate contextual rail. The landing result was unrelated. No external assets.

## Limits and verification
The file uses a closed synthetic scenario with no network, persistence, wallet, authorization, AI call or actual mutation. The role preview demonstrates the entry point, not role enforcement. Screens only inspect milestones, citations, comparisons and case limits. No fabricated resolution, fallback, signatures or acceptance. On phones, the receipt follows related work and may require scrolling.

Local Chrome via Playwright, file URL. Visit all six destinations by data-go at 1440, 390, 320, 768 and 1024. Expand each detail and check document overflow. Run axe on expanded home at 1440 and 390. Initial pass found no horizontal overflow or axe violations within that scope. Initial screenshot review caught a stray mobile arrow and high positioning of the print, corrected in the captured revision.

## Round 2 · 390px receipt visibility
Accepted the high severity finding. In the original one-column order a reader could miss the dispute or assume the proposed terms were active. Added a compact dark receipt immediately below the brief on narrow layouts. It states v2 active, the unpaid total and the included disputed amount, with a single direct route to escrow. The detailed allocation remains lower on the page. The extra row pushes one related record down but avoids delaying the role-specific brief. The escrow view already shows the disputed amount and active version so it omits this shortcut.

## Round 3 · claims and direct inspection
Accepted the high severity trust finding. A missing column is the client’s allegation. The contributor’s response that the field was private is a synthetic counterstatement for this test only. Neither is adjudicated. The receipt and resolution limits remain separate from both. Removed assumptions of fault from related rows, resolver brief, AI and evidence. Direct PR inspection opens Evidence in one click from home and escrow. The client brief now follows that action. On contributor and resolver home the role brief remains first. This adds a button row at narrow widths. At 390px the client’s receipt still ends at y633 of 844.

Chrome regression after revision covered six expandable brief views and five widths without document overflow. Checked both inspection paths at all widths for each role, 30 above-fold actions reaching the evidence view. At 390px the inspection button ends at y473 on client home and y545 on escrow. Expanded home and escrow at 1440 and 390 had no axe violations. No transfers or signed actions.
