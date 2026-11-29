# Design research MCP setup

Validated 2026-11-29 ICT with Codex CLI/app-server **0.166.0**. This is setup and research validation only. Production frontend, root DESIGN.md, design selection, contracts and business rules were not changed.

| Provider / installed name | Final endpoint | Transport | Authentication | Result |
|---|---|---|---|---|
| Refcat / `refcat` | https://mcp.refcat.app/mcp | Streamable HTTP (JSON-RPC responses can use SSE framing) | API key via environment; OAuth also advertised | Operational for app/flow/screen lookup; screen/flow search outage |
| Inspo / `inspo` | https://inspomcp.dev/api/mcp | Streamable HTTP | None | Operational through Codex |
| Made Good Designs / `made-good-designs` | https://madegooddesigns.com/inspiration/mcp/core | Streamable HTTP | None for public research | Operational through Codex |

All three starting URLs remain valid. An inventory entry or successful initialization alone does not establish an operational provider. [Validation](MCP_VALIDATION.md) and [capabilities](MCP_CAPABILITIES.md) distinguish those states.

## Sources and installation choices

- **Codex:** [MCP configuration and authentication](https://learn.chatgpt.com/docs/extend/mcp?surface=cli). Local `codex mcp add --help`, `get --json`, and generated app-server schemas confirmed the installed client's interface. User and trusted-project configuration are supported.
- **Refcat:** [official setup](https://refcat.app/en/guides/mcp), [agent index](https://refcat.app/llms.txt), [pricing](https://refcat.app/en#pricing), [developer API](https://refcat.app/en/developers). The index identifies Streamable HTTP and bearer API keys. No verified official installable npm package, public server repository, stdio transport or legacy SSE endpoint was found in targeted website/GitHub searches. No substitute was installed. Live [protected-resource metadata](https://mcp.refcat.app/.well-known/oauth-protected-resource) points to [authorization-server metadata](https://api.refcat.app/.well-known/oauth-authorization-server), advertising authorization-code/refresh-token grants, PKCE S256 and dynamic client registration. This establishes an OAuth alternative beyond the API-key-focused guide.
- **Inspo:** [official setup](https://inspomcp.dev/mcp), its linked [Nutlope/inspo repository](https://github.com/Nutlope/inspo), and [server README](https://github.com/Nutlope/inspo/blob/main/apps/mcp/README.md). Hosted HTTP is the recommended dependency-free option. Official npm metadata reports `inspo-mcp` **0.2.0**, Node **>=18**, MIT, and that repository. `npx -y inspo-mcp install --client codex --dry-run` can preview client configuration; it was not needed or executed. Direct Codex configuration avoids changing other clients.
- **Made Good Designs:** [official setup](https://madegooddesigns.com/design-mcp-server/), [privacy](https://madegooddesigns.com/design-mcp-server/privacy/), [terms](https://madegooddesigns.com/design-mcp-server/terms/). `/core` is the coding-agent profile; `/inspiration/mcp` is the full public alternative. GitHub search found [Kelkotome/mgd-inspiration-mcp](https://github.com/Kelkotome/mgd-inspiration-mcp), a self-attributed source repository pointing to the service. Its README's six-tool inventory is stale. No reciprocal repository endorsement was established from the setup page; it was not installed or used as executable code. No official npm/stdio installation was established.

No local server package, bridge or external MCP plugin was installed: these are native remote Codex MCP connections. Hosted use needs network access and compatible Codex, without Node/Python/Foundry dependencies. Python and native curl were validation utilities only.

## Existing configuration, backup and preservation

Inspected `C:/Users/USER/.codex/config.toml` before modification, reporting names/field structure and credential presence only. Initial configured inventory: blender, codex_app (disabled), cua_repl, meshy, node_repl and open-design. None of the target providers was present. GuildFlow and Rhythime had no project `.codex/config.toml` in the inspected locations.

Private backups, **outside Git**:

- `C:/Users/USER/.codex/config.toml.guildflow-mcp-20261129-133613.bak` — original configuration before installation.
- `C:/Users/USER/.codex/config.toml.guildflow-mcp-before-oauth-20261129.bak` — installed API-key profile before switching Refcat to the OAuth-ready profile.
- `C:/Users/USER/.codex/config.toml.guildflow-mcp-before-api-auth-20261129.bak` — URL-only profile before the user supplied a key and bearer authentication was enabled again.

Backups may contain unrelated private configuration and must remain local. Neither config nor backups were copied into GuildFlow.

Executed sequentially after backup:

```powershell
codex mcp add inspo --url https://inspomcp.dev/api/mcp
codex mcp add made-good-designs --url https://madegooddesigns.com/inspiration/mcp/core
codex mcp add refcat --url https://mcp.refcat.app/mcp --bearer-token-env-var REFCAT_API_KEY
```

The CLI omitted the pre-existing empty `node_repl.args` field while saving. Detected and corrected this by retaining all original file bytes and appending only the provider tables. Final TOML parsing confirmed all unrelated values unchanged; original bytes remain an exact prefix. No global Git safe-directory or unrelated server setting was changed.

The initial Refcat API-key profile failed startup because `REFCAT_API_KEY` was absent. Temporarily removed its bearer-variable line to verify OAuth discovery. After the user supplied a key and explicitly requested `.env` storage, enabled the bearer profile again. Final new configuration:

```toml
[mcp_servers.inspo]
url = "https://inspomcp.dev/api/mcp"

[mcp_servers.made-good-designs]
url = "https://madegooddesigns.com/inspiration/mcp/core"

[mcp_servers.refcat]
url = "https://mcp.refcat.app/mcp"
bearer_token_env_var = "REFCAT_API_KEY"
```

All are enabled. Refcat authenticated successfully: app search, flow retrieval and an unlocked image/OCR retrieval worked. Final checks still preserve every original unrelated setting and original configuration bytes. Its screen/flow search backend is degraded; see validation.

## Refcat: exact remaining user actions

**Authentication is complete via the supplied API key; no further login/payment is needed for the validated lookup route.** At the user's request, saved it in `G:/GuildFlow/.env` after verifying that `.env` was absent, untracked and ignored by `.gitignore`. Also set the private Windows user environment variable `REFCAT_API_KEY` so Codex can inherit it. Values were entered through a hidden prompt and never printed or committed. Codex does not automatically load this project's `.env`: fully quit/reopen the desktop client to inherit the user variable. Validation subprocesses explicitly imported that variable without printing it.

The following are recovery instructions, not outstanding requests. Baseline Free-plan MCP access does not require payment. No account or subscription was created. The key's exact granted scopes were not independently enumerated; the 18-tool read-only catalog and successful reads were verified, with no writes attempted.

### Option A: native OAuth, current configuration

1. In a local interactive terminal, run `codex mcp login refcat`.
2. Sign in to Refcat in the browser and review/approve its consent screen. Live metadata advertises `openid profile email offline_access`; these differ from API-key catalog/project permissions.
3. Allow Codex's localhost callback to finish. Without browser launch, use `codex mcp login refcat --no-browser` and paste the full callback URL **into that terminal**, never documentation or chat.
4. Reopen Codex/a fresh client to load tools/authentication. Inspect a relevant unlocked result before labeling access operational. When switching from the current bearer profile to OAuth, first back up configuration and remove only Refcat's `bearer_token_env_var` line.

Earlier test: `codex mcp login refcat --no-browser` completed discovery/registration and printed a PKCE authorization URL. Noninteractive stdin closed with `No OAuth callback URL received before input closed`. OAuth approval/token exchange remain unvalidated; the working connection uses the API key instead. The one-time URL/state was not saved in Git.

### Option B: documented API key

1. Sign in at [Refcat](https://refcat.app/dashboard/), then **Account → API keys**. Create a key with `catalog:read` and `projects:read`, without generation/project-write permissions. The key is displayed once.
2. Enter it at a hidden local PowerShell prompt and store it as a user environment variable. Do not put the literal key in a command, Git file, screenshot or chat:

```powershell
$refcatKey = Read-Host -Prompt 'Refcat API key' -AsSecureString
[Environment]::SetEnvironmentVariable('REFCAT_API_KEY', [System.Net.NetworkCredential]::new('', $refcatKey).Password, 'User')
Remove-Variable refcatKey
```

3. Back up the current private configuration, then enable the bearer-variable profile:

```powershell
codex mcp add refcat --url https://mcp.refcat.app/mcp --bearer-token-env-var REFCAT_API_KEY
```

4. Fully quit/reopen Codex so it inherits the variable. For terminal-only validation, import it without printing: `$env:REFCAT_API_KEY = [Environment]::GetEnvironmentVariable('REFCAT_API_KEY', 'User')`.
5. Verify inventory, authenticated tools and a relevant unlocked research result. If the account shows another official endpoint, use that account endpoint. Report `pro_required`/locked results honestly; do not assume paid access.

## Official alternatives and compatibility

- **Inspo stdio:** `codex mcp add inspo -- npx -y inspo-mcp@0.2.0`. Official package verified; fallback not executed because HTTP worked. Node >=18 and CDN access are needed. Optional `TOGETHER_API_KEY` enables vector search locally; hosted/basic catalog use does not require it. Official `?profile=lite&images=none` reduces tools/images for text-only clients; current configuration keeps the full visual profile.
- **MGD full HTTP:** `codex mcp add made-good-designs --url https://madegooddesigns.com/inspiration/mcp`. Direct tools/list returned 113 tools; only `/core` was installed. Optional `/inspiration/mcp/boards` uses Google OAuth for personal boards and is unnecessary for public research.
- **Refcat:** API-key and discovered OAuth paths were investigated; API-key access now works. During the search outage, use `search_apps` → `get_app_flows` → `get_flow` → `get_screen` on an unlocked step. REST also requires credentials and was not substituted for MCP acceptance.
- SSE framing on a Streamable HTTP POST does not establish a separate legacy SSE transport. No unverified `/sse` URL or third-party proxy was installed.

This chat's original tool snapshot did not hot-reload new namespaces. Validation used a **fresh native Codex app-server process**, not a simulated provider. Reopen the desktop client/start a fresh chat to load the new configuration for subsequent research.

## Rhythime reuse

Searched the main checkout, hidden worktrees, text/config filenames/content (excluding dependencies/build/Git data), and asset-ZIP filenames. Historical evidence was found at:

`G:/Rhythime/.worktrees/visual-exploration-v2/docs/visual-exploration-v2/MCP_RESEARCH_EVIDENCE.md`

Copies exist in later visual worktrees. It records Refcat free/locked results, `mgd-design.search_ui_screens/get_ui_screen_code/check_contrast`, and `inspo.recommend/search_screens/get_screen`. The forest-polish report adds source-to-design mappings. Reuse its workflow and access cautions, not a claim of current connectivity. No reusable connection config, API key or installation instructions were found. No Rhythime files/credentials were changed or copied. GuildFlow's older inventory remains historical and is superseded by this validation.
