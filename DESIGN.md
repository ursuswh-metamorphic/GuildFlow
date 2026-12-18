# GuildFlow · Shift book

**Provisional review branch, 18 December 2026.** Founder approval is pending for merge or deployment. The current branch uses [Shift book](docs/design/redesign-v2/07_WINNING_DESIGN.md). The earlier approval below records the baseline only.

![Client brief](docs/design/redesign-v2/screenshots/after/client-home-1440.png)

## Product rules

Lead with the next authorized human decision. A contributor sees assigned work, the client reviews submitted shares and the resolver sees the case record. One dark rail carries role-filtered controls. Project, version and chain availability remain visible. Preserve the native menu, Escape, skip link, focus return and the private inbox. Never turn a missing read into a zero. Keep exact recipients, six decimal token values, deadline rules, canonical checks and wallet confirmations. A dispute is part of outstanding funds. Source mapping, inclusion, quality and acceptance are separate questions.

The conversation is the original record. Present saved AI output with version, source and uncertainty. A correction or vote never substitutes for signatures. Keep technical records accessible through native disclosures and forms operable without a model.

## Visual language

Use DM Sans, tabular amounts, 15px body and 11px monospace annotations. Night #1B2C29 frames paper #F7F6EF. Ink #192A27 carries the reading surface. Lime #DFFF59 marks the next brief. Green #145944 identifies interactive text. Amber hatching calls out contested amounts alongside explicit words. Reserve red for errors. Draw the three plates as a decorative construction diagram. Use the solid cube for the wordmark and line icons beside labels.

Use a 4px base, 16–32px gutters and strong top rules. Keep statements adjacent above 1000px, then stack. Collapse the rail at 850px. Narrow layouts preserve full text and allow vertical growth. Use 44px targets on touch, native controls and dialogs, short color transitions and no required animation. [Component inventory](docs/design/redesign-v2/design-system/README.md) · [Checks](docs/design/redesign-v2/09_FINAL_QA_REPORT.md)

---

# Historical baseline · Modern Guild

![Assembly moodboard](docs/design/v2/qa/screens/assembly-mood-1440.jpg)

Owner selected Concept C (assembly) on 29 November 2026. G-DESIGN is closed after verification against the v2 prototype. This file governs the production frontend. The original draft and gallery remain historical review artifacts.

**Personality.** A shared dispatch room for an independent team. The dark field, condensed titles and square index create a technical identity. A single pale survey print helps a contributor recognize the active project at a glance.

| Design token | Value or rule |
|---|---|
| Page / panel | `#172330` / `#1E2E3D` |
| Ink / secondary text | `#F2F3EB` / `#B2C2D1` |
| Interactive signal | `#DFED88` with `#202E24` text |
| Rule / muted panel | `#445666` / `#2D4053` |
| Display / reading | Barlow Condensed semibold / DM Sans. Use uppercase for short headings and sentence case for evidence. Keep full numeric precision in sans-serif. |
| Rhythm | Compact 168px rail, 20px dispatch gutter and 2px corners. Favor dividers and shared surfaces over nested cards. |

**Structure.** Pair the active commission with a live decision queue. Put evidence and accounts directly below. On desktop a narrow decision or context column precedes the wider record visually. On mobile the evidence is read before its final action. The resolver navigation reduces to the assigned case and an explicit exit from the role preview.

**Components and art.** A square hatch mark, restrained line glyphs and citron action borders distinguish navigation from evidence. The original isometric terrain consists of stacked blue survey blocks with a highlighted summit. It represents project identity; heights encode no business metric. Confirmations use the same exact amounts and fixed names as the other directions.

**Small screens and motion.** Keep the compact text/terrain cover, stack the queue and separate the client share from surrounding text with a small receipt strip. Give menus, tabs and decision buttons a 44px mobile target. Use a 140ms color transition and a short dialog entrance. Preserve an immediate reduced-motion path.

[Workspace](docs/design/v2/qa/screens/assembly-workspace-1440.jpg) · [Payment confirmation](docs/design/v2/qa/screens/assembly-payment-confirmation-1440.jpg) · [Editable tokens and rules](docs/design/v2/prototypes/studio.css)

## Production interaction rules

Use actual authenticated API records. Preserve unknown, loading, empty and failed reads. Restrict product navigation to the user's project role. Cookie sessions use HttpOnly storage and synchronizer CSRF. Keep full integer token precision. Show the chain, fixed recipients, signed timers and irreversible consequence before requesting the user's wallet.

Review the complete manifest and recompute its commitments before EIP-712 signing. Task coordination, evidence provenance, inclusion, financial acceptance and confirmed settlement are distinct facts. Receipt submission stays pending until canonical backend verification. Read failures disable financial decisions. The owner approves public-chain broadcasts separately.

Phase 4 owner authorization (9 December 2026) adds advisory agreement intelligence and mediation inside this visual system. Label generated content and uncertainty, show exact sources, preserve productive silence, and require explicit human proposal review. Intelligence has no signing, voting or settlement authority. Advanced autonomous execution remains deferred.

## Astryx sprint · Modern Guild dispatch board

[Review record](docs/design/astryx/WINNING_DESIGN_DECISION.md) · [Browser comparisons](docs/design/astryx/BROWSER_QA_REPORT.md)

The project name now heads the board. Position a single role-specific review action beside a reconciled balance panel, followed by a review index and recent records. Preserve the survey print inside its own 98:60 frame. Do not make it a chart. The indexed desktop rail expands to 211px to fit the existing domain labels. Use a two-column menu below 850px. Escape returns to its trigger. Project sections lead with records in DOM order. At tablet sizes stack review and editing surfaces.

- Use the existing assembly tokens. #90D6FF marks keyboard focus, #FFE0AA marks a caution. Payment segments use citron, slate blue, hatched amber and lilac for paid, open, disputed and refunded. Disputed funds belong inside outstanding. Include exact values and a text key. Unknown reads must not become zeroes.
- Retain Barlow Condensed at 35–56px for workspace titles and 27px for panel titles. DM Sans carries body text, with tabular numerals for balances. Use 4, 8, 12, 16, 20 and 28px spacing, fluid panel padding and narrow rules. Use a numbered rail and direction arrows with visible labels. Reserve dark Astryx badges for a status. Do not turn each metadata field into a badge.
- Use two-column definition lists for proof facts, stacked review rows instead of clipped financial tables and one label per input. Keep long hashes selectable. Never abbreviate a recipient in a wallet confirmation. Use native details for technical data and progressive disclosure. Use the native modal for blocking reviews with Escape and focus return. No second drawer system.
- Scoped inline pending, unavailable, empty, retry and success messages remain visible in context. Use the personal inbox for durable updates. Avoid transient-only toasts. Keep manual discussion operable without an AI provider. Respect reduced motion. Focus on a new section does not submit a form or request a signature.
