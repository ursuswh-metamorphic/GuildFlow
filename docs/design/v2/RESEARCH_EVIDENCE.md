# MCP field notes · 29 November 2026

Fresh native Codex app-server calls used the three installed remote providers. The session queried the configured tools in a read-only ephemeral context. Images were decoded from returned MCP content blocks and visually inspected in labeled contact sheets. Source media, financial data and signed URLs were excluded from the repository. The [matrix](REFERENCE_MATRIX.md) records 27 distinct selections.

| Provider | Invoked tool | Calls |
|---|---|---:|
| inspo | `find_components` | 1 |
| inspo | `find_similar` | 1 |
| inspo | `get_design_system` | 1 |
| inspo | `get_screen` | 1 |
| inspo | `recommend` | 1 |
| inspo | `search_screens` | 1 |
| made-good-designs | `get_ui_flow` | 2 |
| made-good-designs | `get_ui_screen_code` | 2 |
| made-good-designs | `list_ui_patterns` | 1 |
| made-good-designs | `search_ui_screens` | 19 |
| refcat | `get_app_flows` | 11 |
| refcat | `get_flow` | 8 |
| refcat | `get_screen` | 6 |
| refcat | `search_apps` | 11 |

## Named-product route

Searched Contra, Linear, Attio, Notion, Stripe, Mercury, Wise, DocuSign, GitHub, Bonsai and Deel, then requested the first 18 flows per matched app. The Bonsai and Deel flow requests returned transport errors. Mercury returned catalog metadata. Eight flow records were opened.

| Product | Flow | Steps | Locked |
|---|---|---:|---:|
| Attio | Inviting a team member | 4 | 4 |
| Contra | View an invoice | 3 | 3 |
| Docusign | Sending a reminder | 3 | 2 |
| GitHub | Dashboard | 3 | 3 |
| Linear | Onboarding | 25 | 0 |
| Notion | Onboarding | 15 | 14 |
| Stripe | Canceling a refund | 3 | 3 |
| Wise | Onboarding | 14 | 14 |

Requested only unlocked screen IDs. Linear steps 1, 6 and 19 and the DocuSign mobile home screen contributed actionable references. Linear step 13 was a sparse loading frame. The unlocked Notion record returned text only. The Contra and Stripe records supply no inspected invoice or refund screens. No locked image or underlying media URL was fetched.

## Visual selection

The Inspo embedding search surfaced Dovetail’s chronological changelog. Component discovery returned Alloy’s graphic field and Anthropic’s diagram-led hero. The recommended Viking-ship image had weak relevance and was rejected. Superlist’s actual mobile capture shows white/coral emphasis. Its extracted design system is a secondary description of the site. Static captures cannot establish easing, responsiveness between viewports or keyboard behavior.

Made Good Designs returned a three-step change-review flow and a seven-step checkout flow including failure, confirmation and receipt. Read the returned HTML structure and DESIGN.md for the editorial project tracker; the latter specifies a warm surface, Instrument Serif headings and explicit semantic color roles. No provider HTML was executed or adopted. Keyword collisions mattered: review changes returned testimonials, split allocation returned a document split view, and transaction details returned a task. Only the visible, relevant subpatterns are credited. The invoice, checkout and decline references support a review/recovery sequence. They supply no evidence about blockchain escrow or dispute policy.

[Refcat research guide](https://refcat.app/en/guides/mcp) · [Inspo](https://inspomcp.dev/mcp) · [Made Good Designs](https://madegooddesigns.com/design-mcp-server/)
