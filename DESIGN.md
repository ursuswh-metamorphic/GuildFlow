# GuildFlow visual system — DRAFT / NOT APPROVED

No concept is selected. This document records options for review and **does not authorize production UI**. All artifacts are isolated in docs/design/exploration, with screenshots under docs/design/qa. apps/web contains only a foundation notice. Selection and approval must be explicit, per AGENTS.md and spec 09.

## Directions

| Token | A · Editorial Trust | B · Precision Workspace | C · Modern Ledger |
|---|---|---|---|
| Canvas | #fbfaf7 | #f8f9fc | #f4f7f8 |
| Surface | #ffffff | #ffffff | #ffffff |
| Ink | #242b36 | #252938 | #20363d |
| Muted | #606976 | #62697b | #5b7078 |
| Border | #e2e3e6 | #e0e3ed | #d7e1e4 |
| Accent / action | #2856a0 | #4e46b5 | #12616c |
| Navigation | warm neutral | #202432 dark rail | slate neutral |
| Heading | Georgia editorial serif | Segoe UI / Inter candidate, 600 | Segoe UI / Inter candidate, 500 |
| Radius | 6px | 5px | 3px |
| Desktop rail | 240px | 212px | 200px |

Fonts in review artifacts are local system fonts (Segoe UI, Georgia, Cascadia Code/Consolas); Inter is named as a candidate but not downloaded or claimed rendered. Final font files/license and exact metrics will be pinned after selection. Numbers use tabular figures; C uses monospace for money. No external font request or tracking.

## Shared structure

- 4/8px spacing family: 4, 8, 12, 16, 24, 32, 48; deliberate 44px minimum primary touch target.
- Desktop review 1440×900; tablet 768×900; mobile 390×844. Full-page PNGs preserve content below the initial viewport. Mobile horizontal navigation, stacked inspector and payment receipt, no lost allocation columns.
- Compact project navigation, clear document title, one contextual next action, separate balance labels, contributor ledger, evidence detail, focused payment summary.
- Reusable variants: primary/quiet/text action, informational/accepted/disputed labels, avatar, ledger row, definition pair, provenance label, acceptance fact, alert/loading/empty panel. Labels accompany color.
- Keep production icons to Lucide if used. Explorations use simple text glyphs and an original typographic mark; these are placeholders, not a final icon/logo system.
- Financial surfaces always say Aevum TESTNET / no real value. Synthetic fixture banner persists in concepts. Explicit unavailable states for gas, contract, root and wallet; no invented transaction hashes or live verification.

## Interaction and accessibility

Visible focus, skip link, semantic tables/headings, keyboard-native selects, accessible dialog with Escape/focus return, reduced motion, no animation dependency. Aim WCAG 2.2 AA; automated axe + viewport overflow checks and manual screenshot review are evidence, not a claim of full accessibility certification. Production actions require real auth, ACL, wallet chain verification, readable commitment and receipt reconciliation.

Accepted means a distinct client acceptance of a specific submission, never a provenance level. Claimable is a derived presentation of ACCEPTED after the signed challenge deadline; contract state remains ACCEPTED. Outstanding includes disputed/claimable allocations; do not add subsets to the total again.

## Prohibited patterns

No generic bento dashboard, decorative financial charts, neon/Web3 casino style, excessive status badges, glass tables, fake traction, AI fairness scores, blind hash signing, client-data screenshots, financial success without chain receipt, recipient editing after funding or suggestion that hash proves quality.

## Approval record

- Selected concept: **pending**
- Requested revisions: **pending**
- User approval/date: **pending**
- Final token/font/icon specification: **pending selection**
- G-DESIGN: **not passed** until explicit selection and approval. G-UI remains separate and requires real application data/integration.
