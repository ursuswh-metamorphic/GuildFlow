# GuildFlow — three visual directions for review

**Status: exploration only. No visual direction approved. No live financial UI.**

Open `docs/design/exploration/index.html` directly in a browser, or from this repo run `node scripts/serve-design.mjs` then visit http://127.0.0.1:4173. The review bar switches concept, screen and default/loading/empty/RPC-error states. All files are editable HTML/CSS/JS; no external service or sign-in required.

Same scenario in all directions: synthetic AI support assistant, three contributors, total project 300 tUSD8. M1 funded 180 = Maya 72 / Jonah 63 / Linh 45; M2 120 unfunded. Maya and Linh ACCEPTED after challenge, Jonah DISPUTED. Outstanding is 180; claimable 117 is a subset; paid/refunded both zero. Five project parties signed in the fixture. No actual wallet, source verification, root, gas estimate or transaction is implied.

## A — Editorial Trust

Warm-white/ink, restrained blue, editorial serif headings and generous document spacing. Signature and immutable-term context sit beside the ledger. A deliberate, readable receipt supports the client/contributor trust conversation. Best fit for a professional collaboration product whose core promise is understandable commitments.

Tradeoff: fewer rows above the fold; long evidence sets will need optional compact density. Recommended starting direction, subject to user preference.

![A overview](qa/a-overview-1440.png)

## B — Precision Workspace

Cool neutral surfaces, indigo, compact sans hierarchy and dark navigation rail. More work fits above the fold; evidence list/detail inspection feels central. Best fit for contributors who repeatedly switch between tasks, source records and approvals.

Tradeoff: more operational/tool-like; agreements need deliberate whitespace so compact presentation does not become blind signing.

![B overview](qa/b-overview-1440.png)

## C — Modern Ledger

Slate/white, teal, dark transaction header and confident monospace money. Receipt, allocation proportions and separate financial statuses anchor the experience. Best fit when funding and settlement clarity should lead the product’s identity.

Tradeoff: strongest finance emphasis can overshadow scope/evidence; no banking or fairness guarantees should be inferred.

![C overview](qa/c-overview-1440.png)

## Same-scenario comparison

Scores are **designer judgments on a 1–5 rubric**, supported by visible artifact choices, not measured user research, conversion predictions or visual similarity metrics.

| Criterion / weight | A | B | C | Evidence |
|---|---:|---:|---:|---|
| Workflow clarity / 30% | 4 | 5 | 4 | Same next-action strip and ledger; B’s compact framing gives more immediate workspace context. |
| Financial trust / 25% | 5 | 4 | 5 | A foregrounds signed context; C emphasizes fixed recipient/receipt; B must preserve reading space. |
| Visual craft / 20% | 5 | 4 | 4 | A has the clearest editorial type contrast; B/C intentionally use more utilitarian typography. Subjective judgment. |
| Consistency/responsiveness / 15% | 4 | 4 | 4 | Same tested breakpoints, stacked receipt/inspector and mobile navigation; remaining content density is a review tradeoff. |
| Implementation feasibility / 10% | 4 | 5 | 4 | Shared layout primitives; B translates most directly to dense workspace components. |
| **Weighted result / 5** | **4.45** | **4.40** | **4.25** | Sum of score × declared weight; not a statistically meaningful preference result. |

## Screen and state artifacts

Every default scenario has browser screenshots at 1440×900, 768×900 and 390×844 viewports. PNGs are full page, so their total height can exceed the viewport. Naming: `qa/{a,b,c}-{overview,evidence,settlement}-{1440,768,390}.png`.

Loading/empty/RPC-error states at desktop/mobile: `qa/{a,b,c}-{loading,empty,error}-{1440,390}.png`. These states can be switched for any scenario in the editable artifact; screenshots exercise settlement as the critical financial surface. 45 screenshot files total. Automated QA also checks dialog keyboard/focus behavior and disabled wallet actions.

Quick inspection:

| Direction | Evidence detail | Settlement review | Mobile overview | Mobile settlement |
|---|---|---|---|---|
| A | [desktop](qa/a-evidence-1440.png) | [desktop](qa/a-settlement-1440.png) | [390](qa/a-overview-390.png) | [390](qa/a-settlement-390.png) |
| B | [desktop](qa/b-evidence-1440.png) | [desktop](qa/b-settlement-1440.png) | [390](qa/b-overview-390.png) | [390](qa/b-settlement-390.png) |
| C | [desktop](qa/c-evidence-1440.png) | [desktop](qa/c-settlement-1440.png) | [390](qa/c-overview-390.png) | [390](qa/c-settlement-390.png) |

Research/access limitations: [reference matrix](REFERENCE_MATRIX.md). Proposed tokens, component and accessibility rules: [draft DESIGN.md](../../DESIGN.md). QA findings/results: [QA report](QA.md).

## Decision needed

Select A, B or C and list any desired changes. G-DESIGN stays open until the selection and revised DESIGN.md are explicitly approved. No production implementation follows automatically from a rubric recommendation.
