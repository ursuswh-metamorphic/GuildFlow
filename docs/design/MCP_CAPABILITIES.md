# Design research MCP capabilities

Live inspection: **2026-11-29 ICT**. Tool names are from actual Codex discovery. Full sanitized inventories/calls: [MCP_VALIDATION_DATA.json](MCP_VALIDATION_DATA.json). [Setup and authentication](MCP_SETUP.md).

| Provider | Codex connection / auth | Tools | Relevant research accepted? |
|---|---|---:|---|
| Refcat 1.0.0 | Connected / `bearerToken` | 18 | **Yes**, app search and unlocked Linear flow/image/OCR; screen/flow search degraded |
| Inspo hosted-022f809 | Connected / `unsupported` (no auth needed) | 15 | **Yes**, production website captures and extracted design data |
| MGD Inspiration 1.3 `/core` | Connected / `unsupported` (no auth needed) | 24 | **Yes**, original example screens, code, DESIGN.md and flows |

`unsupported` is Codex's auth-status label for the public connections; calls succeeded. Refcat was accepted only after authenticated relevant lookup and image retrieval, not from connection status alone.

## Refcat

Sources: [setup](https://refcat.app/en/guides/mcp), [agent index](https://refcat.app/llms.txt), [plans](https://refcat.app/en#pricing), [live authentication metadata](https://mcp.refcat.app/.well-known/oauth-protected-resource).

| Discovered group | Tools |
|---|---|
| Filters/categories | `list_facets`, `list_categories` |
| Screens/visual search | `search_screens`, `get_screen`, `search_screens_by_image`, `similar_screens` |
| Flows/history | `search_flows`, `get_flow`, `get_flow_history`, `get_app_flows` |
| Applications | `search_apps`, `get_app`, `similar_apps`, `list_apps` |
| Product emails | `search_emails`, `get_email_html` |
| Projects, read | `list_projects`, `get_project` |

Resource templates: `refcat://screen/{id}`, `refcat://screen/{id}/image`, `refcat://flow/{id}`, `refcat://project/{slug}`. Template read operations were not invoked; corresponding app/flow/screen tools were validated after authentication.

**Authenticated validation:** `search_apps(query="Linear", limit=2)` returned real web/iOS records. Web app `9591f534-b2b8-40aa-a91a-fdbe183d0a5f` reported 1,142 screens and 262 flows. `get_app_flows` returned 40 of 262. `get_flow` returned 25 onboarding steps captured 2024-08-15 (zero locked), and five Projects steps captured 2026-05-20 (four locked). `get_screen` on onboarding step 1 returned an unlocked workspace-creation image and 27 OCR elements with normalized bounding boxes. The 800×500 preview was visually inspected. The unlocked Projects entry returned metadata with no inline image and zero elements; its four locked steps were not accessed.

**Current outage:** all eight representative `search_screens` queries returned `Both search sources are unavailable`. `list_facets` and `search_flows("payment")` returned `getaddrinfo ENOTFOUND apiv2-meilisearch-tnp1dw-meilisearch-1`. These are service errors after authenticated requests, not zero matches or an authentication failure. App search and direct lookup provide genuine relevant results, so Refcat is operational **with search degraded**.

Export/generation/project-write tools require additional permissions/quotas and did not appear in the authenticated 18-tool catalog. Documentation describes 23 tools in a broader permission-dependent surface. No Refcat DESIGN.md/export was requested.

**Free limits:** documentation lists one key, 30 MCP requests/minute, 2,000 returned catalog items per UTC day shared with REST, first two flows per app plus ten weekly trending flows, five monthly shared exports. Actual Projects flow exposed four locked steps of five. The account's exact plan/quota dashboard was not queried. No throttling, exports, generation or writes occurred; no paid upgrade was needed for the validated image.

**GuildFlow use:** shipped-product workspace/onboarding sequences are now verified. During the outage, start with a named app and inspect unlocked flows/screens. Agreement, payment and dispute coverage remains unverified. Inspect capture dates: the validated onboarding image is historical, not a current Linear audit. Do not infer financial patterns from the catalog's noisy intent tags.

## Inspo

Sources: [setup](https://inspomcp.dev/mcp), [official server README](https://github.com/Nutlope/inspo/blob/main/apps/mcp/README.md).

| Discovered group | Tools |
|---|---|
| Brief/search | `recommend`, `search_screens`, `find_similar`, `find_by_color`, `find_examples_for_macrostructure` |
| Screen/system analysis | `get_screen`, `get_design_system`, `compare` |
| Components | `find_components`, `find_reference_components`, `get_reference_jsx` |
| Pages/collections | `get_site_pages`, `list_collections`, `get_collection` |
| Filters | `get_filters` |

**Validated:** eight natural-language searches; Superlist full record with desktop/mobile/full-page image URLs and one inline image; extracted DESIGN.md; page-sequence lookup; multi-page directory. Search returned two inline images per query. A returned Superlist image was decoded locally and visually inspected. DESIGN.md included source/capture date, fonts, heuristic colors, type sizes, spacing and CSS variables. GuildFlow's root design file was not replaced.

The inspected inline image was a **384×512 mobile-oriented capture**, although desktop image fields also exist. Its visible coral/orange accent differed from the frequency-ranked blue palette. The autopsy discussed another layout/viewport. Inspect the intended image rather than treating heuristic tokens/descriptions as authoritative. This is reference data, not accessibility certification.

`get_site_pages(superlist-com)` reported **one landing page only**, not an authenticated in-app task journey. The directory returned Bose (14 pages) and Beauxartsparis (12); coverage varies. No multi-step app flow was visually audited.

**Free limits:** hosted service needs no account/key/paid tier. Official documentation specifies 120 requests/minute per IP per warm instance and a 256 KB request-body cap. No throttling occurred. Local stdio supports optional Together AI embeddings; lexical/catalog operation needs no optional key. The server's MIT license does not license captured third-party brand assets.

**GuildFlow use:** hierarchy, typography, responsive composition and SaaS/fintech marketing references. Superlist, Amie and Forest Admin were adjacent useful finds. Tests showed weak retrieval for e-signature, disputes and transaction receipts; those searches do not establish domain coverage. Use workflow-specific sources too, and preserve approved GuildFlow tokens once selected.

## Made Good Designs

Sources: [setup](https://madegooddesigns.com/design-mcp-server/), [terms](https://madegooddesigns.com/design-mcp-server/terms/), [privacy](https://madegooddesigns.com/design-mcp-server/privacy/).

| Discovered group | Tools |
|---|---|
| UI screens/journeys | `search_ui_screens`, `list_ui_patterns`, `get_ui_screen_code`, `get_ui_flow` |
| Broader references | `search_design_inspiration`, `list_inspiration_themes`, `browse_inspiration_by_theme`, `search_annual_reports`, `search_museum_art` |
| Type/color | `get_font_pairing`, `get_brand_typeface`, `generate_type_scale`, `generate_website_color_palette`, `generate_color_combinations`, `check_contrast` |
| Systems/branding | `generate_design_md`, `design_md_from_references`, `generate_shadcn_theme`, `generate_logo_concepts`, `make_brand_board`, `search_icons` |
| Additional tools | `browse_design_tools`, `run_design_tool` |
| External storage | `save_moodboard` — discovered, **not invoked** |

Live `/core` exposed **24 tools**, versus the setup page's advertised 18 plus two dispatch tools. Direct wire inspection of the full endpoint exposed **113**; this was not another installed connection or a Codex execution test of all 113. `browse_design_tools(category="ui", role="ui-ux-web")` returned 17 tools with schemas. Dispatch was not invoked. Codex advertised gallery resource `ui://mgd/gallery-v1.html`; the gallery app was not rendered/tested.

**Validated:** eight broad searches, taxonomy, project-tracker/version-history refinement, an inline tracker image, HTML and DESIGN.md retrieval, three-step review flow, and seven-step checkout including an error. Taxonomy reported **5,390 screens, 272 patterns, 28 flows**; these are service-reported counts, not independently audited. Static website/GitHub counts lag live discovery.

These screens are **original fictional product examples**, not screenshots proving real product use. Fernway's tracker, approval queue and version history are useful compositions. Checkout is fictional Juniper Supply commerce, not blockchain escrow. Returned HTML was inspected as text (doctype, title, credit, no script tags); not executed/integrated. The tracker image was visually inspected at 2880×1800.

**Free limits:** public endpoints need no account/key/subscription. No numeric request quota was published in examined setup/terms; reasonable use applies and abuse may be limited. No throttling occurred. Optional Google OAuth concerns personal boards. Public moodboard creation writes remotely and was unnecessary. The privacy policy describes query/IP/client logging; only generic research phrases were sent.

Credit screens as **“UI by Made Good Designs”** with page links. Tool output permits adapting original UI examples and asks to retain its credit comment in copied files. Third-party brand/museum references have separate rights. No reference asset or HTML was copied into the application.

**GuildFlow use:** compare editorial/minimal composition, review queues and document diffs; inspect example token briefs/code and error/confirmation states. Use specific pattern IDs after broad search. No dispute, e-signature or escrow implementation was validated. Bulk approval, restore, AI summaries and sample checkout powers must not change GuildFlow's financial rules.

## Design gate implications

All three providers satisfy research operability, with Refcat's search outage and entitlement limits recorded. This does **not** select a concept, approve DESIGN.md, complete all flow research or authorize production frontend. The design review gate remains open. Config backups, credentials, image binaries and full third-party HTML/DESIGN.md stayed out of Git; committed evidence contains public IDs/URLs, inventories and summarized outcomes.
