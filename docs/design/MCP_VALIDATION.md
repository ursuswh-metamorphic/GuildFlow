# Design research MCP validation

Date: **2026-11-29, Asia/Saigon (ICT)**. Starting HEAD: `4bb359a`, branch `foundation/phase-0`, initially clean. Codex CLI/app-server **0.166.0**. [Setup/authentication](MCP_SETUP.md), [capabilities](MCP_CAPABILITIES.md), [sanitized evidence](MCP_VALIDATION_DATA.json).

## Acceptance result

| Provider | CLI inventory | Codex connection | Tools | Real research call | Operational |
|---|---|---|---:|---|---|
| Refcat | Enabled | Connected; `bearerToken` | 18 | App search, flow lookup and unlocked image/OCR succeeded; screen/flow search errors | **Yes — search degraded** |
| Inspo | Enabled | Connected, no auth required | 15 | Eight searches plus four detail calls succeeded | **Yes** |
| Made Good Designs | Enabled | Connected, no auth required | 24 | Eight searches plus eight detail calls succeeded | **Yes** |

**All three providers retrieved genuine relevant research through Codex.** Across both phases: **46 tool calls: 35 successes, one pre-key authentication rejection, and ten authenticated Refcat service errors**. Successes comprise 28 Inspo/MGD calls and seven Refcat calls. No fabricated result, paid subscription, public moodboard, financial operation, production UI or design approval is included.

## Method: actual Codex tool execution

The chat's original tools did not reload after configuration changes. Validation launched installed `codex app-server` and used its real JSON-RPC MCP client in an ephemeral read-only context. No model turn or delegated coding task ran. Unrelated servers/plugins were disabled only by overrides for that subprocess; stored configuration was preserved.

Executed local commands:

```powershell
codex --version
codex mcp list
codex mcp add --help
codex mcp get inspo --json
codex mcp get made-good-designs --json
codex mcp get refcat --json
codex app-server generate-json-schema --out C:\Users\USER\AppData\Local\Temp\guildflow-codex-mcp-schema
python C:\Users\USER\AppData\Local\Temp\guildflow_mcp_validate.py
python C:\Users\USER\AppData\Local\Temp\guildflow_mcp_validate.py C:\Users\USER\AppData\Local\Temp\guildflow-mcp-queries.json
python C:\Users\USER\AppData\Local\Temp\guildflow_mcp_validate.py C:\Users\USER\AppData\Local\Temp\guildflow-mcp-details.json
python C:\Users\USER\AppData\Local\Temp\guildflow_mcp_validate.py C:\Users\USER\AppData\Local\Temp\guildflow-mcp-refined.json
```

Temporary harness RPC sequence, verified against generated local schemas:

1. `initialize`: client `guildflow_mcp_validation`, version `1.0`, experimental API enabled; then `initialized` notification.
2. `thread/start`: `cwd=G:/GuildFlow`, `ephemeral=true`, `approvalPolicy=never`, `sandbox=read-only`.
3. `mcpServerStatus/list`: context ID, each `serverName`, `detail=full`; inspected tools, connection/auth, resources/templates.
4. `mcpServer/tool/call`: `threadId`, `server`, `tool`, exact `arguments` recorded in MCP_VALIDATION_DATA.json. Inspected text/metadata and decoded three image blocks already returned by tools, including Refcat after authentication.
5. Terminated the temporary app-server. No persistent user chat or application file was created by the validation context.

Harness/plans/raw responses remain in local temporary storage. Committed JSON is a sanitized projection excluding credentials, tokens, authorization URLs, session headers, image bytes and full third-party code. Exact tool names and arguments support rerunning through a newly loaded Codex client.

## Representative searches: actual results and relevance

Each phrase was sent verbatim to both public providers. Inspo: `query`, `limit=2`, `detail=concise`, `maxTokens=1600`. MGD: `query`, `device=web`, `limit=2`. Counts are not relevance scores. JSON records individual source/page URLs.

| Query | Inspo actual results (2 each) | MGD actual results | GuildFlow assessment |
|---|---|---|---|
| Premium SaaS workspace dashboard | `workspace-google-com` (Google Workspace); `amie-so` | Patchbay landing `dfefde8ed2dc`; Tallyfold analytics dashboard `17372874609b` | Broad SaaS hierarchy; landing pages do not establish authenticated workspace behavior. |
| Freelancer collaboration platform | `brevo-com`; `campaignmonitor-com` | Fernway document editor `8e84e2cc6deb`; flow canvas `8132c715d952` | Inspo marketing-platform matches weak. MGD collaborator/comment examples partial; “freelancer”, “platform” unmatched. |
| Project management interface | `superlist-com`; `sanity-io--projects` | Fernway tracker `ac4777253fab`; case study `2a6e7903e9e8` | Tracker and Superlist useful; Sanity/portfolio adjacent. MGD reported “management” unmatched. |
| Fintech escrow dashboard | `forestadmin-com`; `coinbase-com` | Mintwell welcome `ce723d87167f`; KYC `faa6a23a91a6` | Fintech-adjacent only. MGD lacked “escrow”, “dashboard”; KYC is not requested GuildFlow scope. No escrow reference accepted. |
| Agreement review and electronic signature | `creativereview-co-uk`; `hugeinc-com` | Testimonials `d107406a3928`; time-off review `8aa0db742b4d` | Broad lexical matches; no e-signature/agreement reference accepted. MGD lacked “agreement”, “electronic”, “signature”. |
| Contribution evidence timeline | `coda-io`; `everlaw-com` | Wardline cybersecurity landing `b3fecb015dcc`; Fernway Gantt `4de5d9fb9466` | Adjacent docs/legal/timeline material, not proof of a contribution-evidence workflow. |
| Dispute resolution interface | `algolia-com`; `amie-so` | **0 results**; no “dispute”/“resolution” match | No relevant dispute interface found. Successful protocol response does not establish coverage. |
| Payment confirmation and transaction details | `nanorcollection-com`; `bandcamp-com` | Password reset `6d441c01dc4c`; media-delete dialog `ec5d0b7d188a` | Not accepted payment references. MGD lacked “payment”, “transaction”. |

Before a key was supplied, Refcat `search_screens({"query":"Premium SaaS workspace dashboard"})` returned `Authentication required`, `isError: true`. After the user supplied a key, **all eight phrases** were run through Refcat with `limit=2`, `includeImages=false`; every one returned `Both search sources are unavailable`. These are failed searches, not zero-result searches. The successful named-app route below establishes relevant research access despite that outage.

## Authenticated Refcat follow-up

The user supplied a key and explicitly requested `.env` storage. Verified `.env` was absent, untracked and ignored, then wrote it through a hidden input prompt and set the private Windows user environment variable. No key value was displayed or added to Git. Configuration was backed up before enabling `bearer_token_env_var = "REFCAT_API_KEY"`; unrelated settings/original bytes remain preserved.

Executed the same Codex harness with `guildflow-mcp-refcat-auth.json`, `guildflow-mcp-refcat-fallback.json`, `guildflow-mcp-refcat-flow-details.json` and `guildflow-mcp-refcat-screens.json` under the same temporary directory. Each subprocess imported the local user environment variable without printing it. The sanitized JSON contains **17 authenticated Refcat calls: seven successes, ten service errors**, without temporary media URLs.

| Tool / arguments | Actual outcome |
|---|---|
| `list_facets({})` | `isError: true`, `getaddrinfo ENOTFOUND apiv2-meilisearch-tnp1dw-meilisearch-1` |
| Eight representative `search_screens` queries | Each `isError: true`, `Both search sources are unavailable` |
| `search_apps(query="Linear", limit=2)` | Success: Linear web app `9591f534-b2b8-40aa-a91a-fdbe183d0a5f`, 1,142 screens/262 flows; iOS `a9c8e2d8-2d18-4d27-88be-a89ea6f82028`, 372 screens/94 flows. This is a genuine relevant project-workspace research query. |
| `get_app(appId="9591f534-b2b8-40aa-a91a-fdbe183d0a5f")` | Success: Linear, web, “The system for product development”; counts match search. |
| `get_app_flows` with that ID, default limit 40 | Success: 40 entries of 262; onboarding, issue creation, projects, views and other flows. Historical Rhythime ID was revalidated against current returned data. |
| `search_flows(query="payment", limit=2)` | Same internal-host DNS error as facets; no payment reference accepted. |
| `get_flow` on returned Onboarding ID ending `64ae582c-747c-4c77-8629-812abcbef186` | 25 steps, `lockedSteps=0`, captured 2024-08-15. Ordered signup/workspace/email/team screens; historical capture, not current product audit. |
| `get_flow` on returned Projects ID ending `92790750-e63d-4355-a401-f1d5236bf981` | Five steps, `lockedSteps=4`, captured 2026-05-20. Only the entry step was requested; locked steps were not accessed. |
| `get_screen` on Onboarding step 1, `image=small`, `includeElements=true` | `locked=false`; actual inline image plus 27 OCR elements/normalized boxes. Original dimensions 3024×1890; returned preview 800×500. Visually verified “Create your workspace”, Google/email actions, terms and login link. |
| `get_screen` on Projects step 0, same options | `locked=false`, metadata only, no inline image and zero elements. No image availability claimed for this entry. |

Full flow/screen IDs are in the sanitized evidence. No Refcat DESIGN.md/export/generation or account writes were requested. App search and direct lookup meet operability; natural-language screen/flow search remains a documented service outage. Account plan/scopes/quota dashboard was not independently enumerated. No further user authentication/payment is required for the working route.

## Detail retrieval and refinement

| Call / identifier | Actual result inspected | Interpretation / limitation |
|---|---|---|
| Inspo `get_screen(slug="superlist-com")` | Source https://www.superlist.com; capture 2026-06-01; hero/full-page/mobile URLs, palette/fonts/autopsy, inline WebP | Captured website reference, not an authenticated task session. |
| Inspo `get_design_system(slug="superlist-com", live=false)` | Markdown brief: type ramp, heuristic colors, spacing, CSS variables/source date; https://inspomcp.dev/d/superlist-com/DESIGN.md | Extraction validated; no live supplementation requested. |
| Inspo `get_site_pages(siteSlug="superlist-com", maxTokens=2400)` | `pageCount: 1`, `sequence: landing`, “Only the landing page was captured for this site.” | Cannot present as multi-step user flow. |
| Inspo `get_site_pages(limit=2, maxTokens=1800)` | Directory: `bose-com` 14 pages; `beauxartsparis-fr` 12 | Discoverable multi-page coverage; not walked/audited. |
| MGD `get_ui_screen_code(screen_id="ac4777253fab", format="design_md")` | Fernway light/dark tokens, typography, spacing, radii, component roles | Example brief, not GuildFlow approval. |
| MGD same ID, `format="html"` | 39,466 characters returned text; doctype, Fernway title, credit, zero script tags | Source exists; not executed/imported/shipped. |
| MGD `get_ui_flow(flow="review-changes", device="web", style="editorial", include_errors=true)` | Notifications `19f1ba56a511`, approval queue `82c189cb2dea`, history `f179f60cb110` | Relevant review/diff composition, not binding financial acceptance/e-signature. |
| MGD `list_ui_patterns()` | Reports 5,390 screens, 272 patterns, 28 flows | Used actual taxonomy; totals not independently audited. |
| MGD `browse_design_tools(category="ui", role="ui-ux-web")` | 17 tools with purpose/schema/URL | Discovery validated; dispatcher not invoked. |
| MGD `search_ui_screens(query="project tracker", pattern="project-tracker", device="web", style="editorial", limit=1, previews=true)` | Fernway editorial tracker `bb77419f8c49`, screenshot URL and inline image | Useful overview reference; fictional data. |
| MGD `search_ui_screens(query="version history", pattern="version-history", device="web", style="editorial", limit=1)` | Document diff `f179f60cb110` with version timeline | Useful composition; restore/AI controls must not override anchored immutability or financial authority. |
| MGD `get_ui_flow(flow="checkout", device="web", style="minimal", include_errors=true)` | Seven steps: includes checkout `9949997701b1`, declined `24a42cca7d81`, confirmation `77dd084508fd`, receipt `fd35bf2152ec` | Error/confirmation structure; fictional retail/card flow, not actual payment or chain receipt. |

**UI by Made Good Designs:** [minimal tracker](https://madegooddesigns.com/inspiration/ui/project-tracker-web-minimal-ac4777253fab), [editorial tracker](https://madegooddesigns.com/inspiration/ui/project-tracker-web-editorial-bb77419f8c49), [review flow](https://madegooddesigns.com/inspiration/ui/flows/review-changes?platform=web&style=editorial), [version history](https://madegooddesigns.com/inspiration/ui/version-history-web-editorial-f179f60cb110), [checkout flow](https://madegooddesigns.com/inspiration/ui/flows/checkout?platform=web&style=minimal). These are original fictional UI examples. No screenshot/code was copied into GuildFlow runtime files.

### Visual inspection

Decoded returned MCP image blocks locally and opened with the image viewer:

- Inspo Superlist: 384×512 WebP. Dark mobile hero, white/coral headline, orange CTA, phone preview, cookie overlay. Metadata/autopsy includes other viewport descriptions; heuristic blue palette does not represent the visible primary coral accent. Check actual viewport/image.
- MGD editorial tracker: 2880×1800 WebP. Warm light surfaces, left rail, project table, phase progress, avatars and right rail for checklist/milestones/capacity/activity. Useful layout; fictional totals must not become GuildFlow metrics.
- Refcat Linear onboarding: returned 800×500 WebP, original record 3024×1890, captured 2024-08-15. Centered workspace-creation form with a purple Google action, secondary email action and compact terms/login text on a light background. Actual image and 27 OCR elements were retrieved and inspected. No locked image was accessed.

Temporary images were inspected only. No new GuildFlow browser QA, mobile adaptation audit, accessibility certification or user approval is claimed.

## Errors, alternatives and blockers

| Attempt | Actual outcome / resolution |
|---|---|
| Initial sandbox `Set-Location G:/GuildFlow` / `G:/Rhythime` | Access denied; scoped elevated commands accessed authorized directories. No approval-review rejection occurred. |
| Initial Git status | Dubious ownership on G:; used per-command `git -c safe.directory=G:/GuildFlow`, without global changes. |
| CLI config preservation | Detected dropped empty `node_repl.args`; restored original bytes plus additions. Parsed and byte-prefix checks passed. |
| Initial Refcat bearer profile | Initially failed: `REFCAT_API_KEY` absent. URL-only profile permitted discovery. After the user supplied a key, restored bearer-variable profile and verified authenticated reads. |
| Python urllib to Refcat | `CERTIFICATE_VERIFY_FAILED: certificate has expired`. Native curl/Schannel and Codex succeeded with normal TLS verification. Client/trust-path-specific evidence, not global outage. TLS verification was never disabled. |
| Python default-UA fetch of MGD setup webpage | HTTP 403. Official web browsing and Codex MCP endpoint worked; no proxy/bypass installed. |
| Refcat native HTTP probes | HEAD 401/bearer challenge. POST initialize 200/server 1.0.0/SSE-framed JSON. tools/list 200/18 tools. Unauthenticated search 401, `{"error":"login_required"}`. Public discovery, protected research. |
| Refcat OAuth | Metadata retrieved; `codex mcp login refcat --no-browser` printed PKCE URL, then failed on noninteractive stdin closure. User sign-in/consent and token exchange not completed. |
| Authenticated Refcat search backend | Eight screen queries failed with `Both search sources are unavailable`; facets/flow search failed with internal-host DNS error. Official app search → flow → unlocked screen route succeeded, so no unverified package, proxy or transport workaround was installed. |
| Inspo alternative | Official npm 0.2.0/repository/Node >=18 verified. No fallback execution needed after HTTP success. |
| MGD full endpoint | Direct tools/list returned 113; only `/core` installed. No boards/OAuth connection. |
| Preliminary local inspection | Wrong sandbox TEMP and guessed InitializeParams path corrected to actual temp directory and `v1/InitializeParams.json`. Harness-path errors, not provider failures. |
| Initial documentation write | Windows rejected an oversized shell command with error 206; no document mutation occurred. Retried using file patches. |
| Authenticated-report staged scan | Windows cp1252 decoding of Git's UTF-8 diff raised UnicodeDecodeError, stopping before commit/push. Set the temporary checker's subprocess decoding explicitly to UTF-8; all checks then passed. No credential value was printed. |

Authentication recovery instructions: [MCP_SETUP.md](MCP_SETUP.md#refcat-exact-remaining-user-actions). API-key authentication is complete and a relevant unlocked image was inspected. Reopen the desktop client to inherit the user environment variable. Search recovery depends on Refcat's service; no further login/payment is indicated by the working app/flow/screen route.

## Repository verification and scope

Documentation only. Relevant checks: live MCP acceptance, unrelated-config preservation, report/evidence consistency, local Markdown links, secret patterns and `git diff --check`. Application tests/build, contract fuzzing and browser suites were not rerun because application code, generated interfaces and design artifacts are unchanged. Prior results are not tests of this MCP setup.

Final checks/publication are recorded in docs/STATUS.md. G-DESIGN is unapproved; production frontend remains on hold.
