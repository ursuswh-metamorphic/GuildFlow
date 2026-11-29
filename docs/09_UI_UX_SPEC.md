Owner decision — 29 November 2026. Concept C, Modern Guild (assembly), is approved. Root DESIGN.md is the finalized design system. G-DESIGN is closed. Historical exploration instructions below describe the completed selection process. G-UI remains subject to actual frontend validation.

# 09 — UI/UX specification & mandatory design exploration gate
**Design-first, not template-first.** User requires high-quality UI. The following is a brief and research workflow, not approved visual design. Do not generate production frontend until design gate is reviewed; backend/contracts may proceed in parallel. English UI for international freelancers, Vietnamese docs acceptable. Desktop-first workspaces, mobile-friendly key flows.

## 1. Reuse Rhythime's MCP workflow
The prior `visual_exploration_sprint_v2.md` recorded actual research using **Refcat, Made Good Designs, Inspo**. Refcat returned some 0-result / pro_required results; do not invent inaccessible examples. Made Good Designs returned design guidance/variants; Inspo returned real product references. Reuse research → reference matrix → concepts → visual review, not Rhythime's mascot, emerald-cream palette or productivity layout.

Codex: run `codex mcp list` first; inspect already configured servers and their advertised tools. Use existing authenticated connections; do not expose keys or install unknown servers automatically. Prior connection references (verify official setup and current status before adding):
- Refcat — `https://mcp.refcat.app/mcp` — search real workflows/screens; record source and access limitations.
- Inspo — `https://inspomcp.dev/api/mcp` — real SaaS/product examples, layout/typography/interaction.
- Made Good Designs — `https://madegooddesigns.com/inspiration/mcp/core` — design patterns, style variants, DESIGN.md guidance.
If unavailable, record exact error, use accessible public official product screenshots/docs and manual research. Do not assert MCP used when not called. Optional Figma/Stitch/Pencil for editable design mockup only if available; Playwright MCP or Playwright local for browser QA. No need to buy pro access without user approval.

## 2. Reference matrix (research targets, NOT findings)
| Flow | Products to search (not predetermined winners) | Evaluate |
|---|---|---|
| Project overview / task detail | Linear, Height historical, Notion, Asana | hierarchy, density, compact rows, task context |
| Agreement / proposal / review | DocuSign, Dropbox Sign, GitHub PR review, Linear issue | diffs, signers, reviewer status, irreversible action clarity |
| Evidence / activity timeline | GitHub PR, Vercel deployments, Sentry, Linear | source provenance, timestamps, activity grouping, detail drawer |
| Financial / escrow | Stripe Dashboard, Wise Business, Mercury, Request Finance | balance hierarchy, transactions, payment states, fee/amount disclosure |
| Wallet signing / transaction | Safe, Coinbase Wallet, Rainbow | simulation/confirmation, wrong chain, pending/reverted states |
| Dispute / evidence review | GitHub review, support case dashboards, Kleros | chronological evidence, opposing claims, clear resolution actions |
| Client portal | Stripe invoices, Deel, Bonsai | simple approval/funding, minimal setup, trust language |
| Landing/onboarding | Linear, Stripe, Wise, Vercel | clear promise, visual restraint, trust signals, concise CTA |

Research target: 12–18 accessible references across ≥5 flows, including at least 3 payment and 3 agreement/evidence references. For every reference save tool/source URL, title/product, screenshot or description if permitted, observed pattern, what to borrow abstractly, what NOT to copy, relevance, access limit. Respect licenses, no copying brand assets, screenshots not runtime UI. Avoid one arbitrary Dribbble screenshot as whole app. Output `docs/design/REFERENCE_MATRIX.md` and `docs/design/REFERENCES/` only when allowed. No unsupported screenshot claims.

## 3. Three concept directions (provisional)
Create three coherent high-fidelity concepts of same dashboard, evidence detail and settlement review, identical synthetic data and task goals.
A — **Editorial Trust**: warm-white/ink, restrained blue, clear type, spacious contract and financial details; trustworthy professional feel.
B — **Precision Workspace**: neutral cool surfaces, subtle indigo, dense but legible, keyboard-friendly workflows; Linear-inspired hierarchy without cloning.
C — **Modern Ledger**: slate/white, teal or cobalt accents, confident numeric typography, strong transaction/timeline structure; fintech clarity without crypto casino aesthetic.
Avoid overuse of gradients, generic bento dashboard, oversized cards, neon/Web3 visuals, excessive badges/icons, glassmorphism on data tables, decorative animations. Design for real content, not just landing page. Provisional fonts: Geist or Inter, tabular numbers; choose after research. Use one icon family (Lucide), 4/8px spacing, clear semantic color tokens, WCAG 2.2 AA target, text labels in addition to color. Contrast test, reduced motion, focus visible, keyboard navigable. No arbitrary visual similarity scores.

Concept review matrix (1–5 rubric with evidence, not measured user research): workflow clarity 30%, financial trust 25%, visual craft 20%, consistency/responsiveness 15%, implementation feasibility 10%. Compare concepts using same scenarios. Show desktop 1440×900, mobile 390×844, important error/empty states; user selects concept before production UI. Save `docs/design/CONCEPTS.md`, images or editable design file references, and approved `DESIGN.md` at repo root: selected concept, tokens, typography, spacing, grid, component variants, iconography, accessibility, examples and prohibited patterns. Do not silently override user preference.

## 4. IA / routes
| Route | Main outcome |
|---|---|
| `/` | landing: agreement → evidence → protected payout; no fake metrics/testimonials |
| `/onboarding` | create/join guild, sign in, bind wallet progressively |
| `/g/[guildId]` | overview: actionable milestones, upcoming approvals, earnings/escrow, activity |
| `/p/[projectId]` | project overview, task list, milestones; role-based actions |
| `/p/[projectId]/agreements` | current agreement, versions, proposal diff and signers |
| `/p/[projectId]/evidence` | per-person/milestone timeline, filter and verify drawer |
| `/p/[projectId]/payments` | funded/available/paid/refunded, tranche status, review & wallet actions |
| `/p/[projectId]/disputes` | case list, timeline, evidence comparison, resolver decision |
| `/p/[projectId]/client` | simplified invitation/funding/review for client |
| `/settings` | profile, wallet/network, integration permissions |
Optional AI panel contextual (not a full chat page). Workspace nav stays consistent; financial confirmation is focused, not hidden in modal chains. Client only sees authorized project/evidence. Use progressive disclosure for blockchain details (explorer one click, hashes copyable). Always show Aevum TESTNET / no real value at money screens.

## 5. Critical screen content & interaction
- Dashboard: one prominent next action per role, no synthetic totals; contextual demo data clearly labeled. Financial summary separate funded/outstanding/paid/refunded; avoid double-counting.
- Agreement composer: preview scope, exact per-person amount, deadline/review/challenge/fallback, signer checklist, v1 vs v2 diff; indicate funded obligations locked. No blind signature; show chain and contract. Show votes as advisory, signatures as binding.
- Evidence timeline: filters by contributor/milestone/task/source; distinct RECORDED, SOURCE_VERIFIED, ACCEPTED (separate acceptance fact). Detail drawer shows source link, canonical record, hash, proof result and anchor tx; do not imply PR count equals effort. Missing source/revoked access/tampered proof states.
- Payment review: display exact token units formatted to 6 decimals, shortened address + full copy, chain/token, fixed payee list, estimated gas and total; confirm wallet transaction, pending/reverted/confirmed, explorer; no fake success. Claim action may be permissionless but recipient fixed. Wrong chain, insufficient gas/token, rejected signature, stale agreement, unresolved dispute.
- Dispute view: affected tranche only, disputed amount, deadline, agreed fallback, both sides evidence, resolver role, award preview, resolution hash. AI summary explicitly nonbinding with citations. No destructive one-click hidden actions.
- Responsive: sidebar collapses; tables become scrollable or structured list without losing columns; primary actions accessible; 44px touch targets preferred; skeletons preserve layout; accessible dialogs and keyboard focus return.

## 6. Codex handoff prompt (copy into Codex)
```text
You are GuildFlow's product designer and frontend lead. Read docs/01,02,05,06,07,08,09 and AGENTS.md. Do NOT implement production UI yet. Inspect `codex mcp list` and use the existing Refcat, Inspo and Made Good Designs MCPs (the Rhythime research workflow) through their actual advertised tools. Record inaccessible/pro-only results honestly. Research 12–18 accessible SaaS/fintech references across agreements, evidence, escrow, disputes and client UX; build the source-backed reference matrix. Generate three coherent high-fidelity concept directions with the same synthetic data on overview, evidence detail and settlement review. Include mobile, loading, error and empty states; use the weighted rubric in 09. Keep GuildFlow's workflow and financial security invariants unchanged. No generic template cloning or crypto casino aesthetics. Produce concept artifacts and DESIGN.md draft; request user selection before shipping production UI. Once approved, implement tokenized React/Tailwind/shadcn components. Run Playwright screenshots at 1440, 768, 390 widths, compare against selected reference and approved design, log defects with screenshot paths, fix and rerun. Do not fabricate tool results or claim completion if visual QA is missing.
```

## 7. Visual quality gate
G-DESIGN: source-backed reference matrix, 3 concepts, explicit user choice, approved DESIGN.md. G-UI: actual browser screenshots at 1440/768/390 widths, no unintended horizontal overflow/clipping, contrast/focus, complete empty/error/loading/success states, clear financial labels, no layout shift on pending tx, real data integration, keyboard smoke. Review with separate reviewer agent if available; log issues and fix P0/P1 visual or functional problems before demo. No frontend completion solely because build passes. Screenshots in `docs/design/qa/`; don't commit client/private data.
