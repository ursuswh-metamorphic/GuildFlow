# Astryx baseline audit

18 December 2026 · [56aef46736521eaf037786601527a55699b8e82b](https://github.com/ursuswh-metamorphic/GuildFlow/commit/56aef46736521eaf037786601527a55699b8e82b) · Local production build. The integration run captured [18 views at five widths](screenshots/before/) for 90 viewport images. The staged V2 harness expanded widths and aligned the intercepted fixture to test-token precision. The application under test was the Astryx frontend.

## What ran

| Test | Coverage and result | Limit |
|---|---|---|
| [node scripts/ux-roles.mjs before](../../../scripts/ux-roles.mjs) | Landing, client and resolver completed with empty error lists. Menu Enter/Escape and focus return, evidence dialog, disabled acceptance on incomplete facts, refresh to readiness, simulated 503 on preparation, open amendment and resolver selection. | Local Chrome with intercepted responses. Aevum identifiers designate the fixture. No chain request, signature, acceptance or payout established. |
| [GF_BROWSER_MEMORY=1, python -m pytest -q tests/test_browser_memory.py](../../../backend/tests/test_browser_memory.py) in backend | One passed in 22.89 seconds with a Starlette TestClient deprecation warning. The [browser bridge](../../../scripts/browser-memory.mjs) read captured sources, corrected a candidate, posted to discussion, inspected activity, changed read status, read a task revision and uploaded synthetic evidence. | Local PostgreSQL and FastAPI handlers, synthetic contributor project on chain 31337 with a saved analysis and provider disabled. Does not exercise live model inference or real browser sign-in. |

The harness resizes populated views. The expanded client path opens six disclosures per width. Remaining checks mostly interact at desktop width. A mobile screenshot is evidence of layout, not an independent end-to-end mobile attempt. Direct client navigation at desktop takes two clicks from the selected workspace to the PR detail via Evidence center and the PR. The script opens and closes the menu separately at 390px.

## Friction inventory

Severity reflects potential decision risk in the observed state. No occurrence rates or participant preferences were measured.

| Reproduction and observed issue | Severity and risk | Design response to evaluate |
|---|---|---|
| [Open the landing page at 390](screenshots/before/landing-390.png). Enter workspace and Start your workspace lead to the same sign-in area. The first screen omits the test asset context. | Medium · a newcomer may expect immediate project creation or live payment. | Describe testnet and no real value early. Explain email entry and the next step. |
| [Select Northstar as client](screenshots/before/client-home-1440.png). Eleven navigation buttons, numbered independently of a second review index. The submitted count has no amount beside it. [On a phone](screenshots/before/client-home-390.png), funds run below the first viewport. | Medium · the outstanding amount and the amount under review require separate lookups. | Keep one primary action, group related destinations and label the outstanding amount including disputed funds. |
| [Open the proposal at 320](screenshots/before/proposal-320.png). The initial fixture showed v2 without version rows. The final comparison includes the active and earlier rows. [Contributor agreement](screenshots/before/agreement-390.png) shows active v1 and zero collected signatures. | High · partial synthetic records can look like an unsigned active agreement. These fixtures do not establish a contract fault. | Distinguish absent local details from an unactivated project. Clarify which signatures were returned. |
| [Open intelligence at 1440](screenshots/before/memory-1440.png). Provider unavailable, historical job succeeded and context changed coexist. [At 390](screenshots/before/memory-390.png), issue creation precedes the saved result. | High · a stale suggestion can appear current. | Keep the warning beside the saved result, identify its base version and place technical identifiers behind a disclosure. Preserve manual discussion. |
| [Open acceptance and refresh](screenshots/before/client-390.png) to [complete facts](screenshots/before/client-ready-390.png). Review durations appear as seconds and the ISO deadline wraps across lines. | Medium · users must translate the window while checking a long address. | Group deadline and affected amount. Preserve exact timezone and duration for review. |
| [Open the assigned case at 320](screenshots/before/resolver-320.png). Project select truncates the name, while payee wraps and the deadline takes multiple lines. | Medium · similar names increase selection risk. | Keep a readable full context outside the picker and retain full recipient identity. |
| [Open Settings at 320](screenshots/before/settings-320.png). The first section offers identity, revoke and binding before joining or starting a guild. | Medium · a first-time user may overlook the project entry point. | Provide task-specific setup guidance and preserve separate wallet authorization. |

**Keep these strengths.** [Proof detail](screenshots/before/proof-390.png) separates source mapping, human quality review and the separate acceptance field. [Failed ledger](screenshots/before/dashboard-390.png) offers retry without inventing a zero balance. [Task history](screenshots/before/work-320.png) separates coordination from acceptance. [Inbox](screenshots/before/inbox-320.png) states who can see each update.

## Performance observations

[Raw observations](benchmarks/before.json) from [the local landing measurement](../../../scripts/v2-performance.mjs). Each width received 894,795 decoded JS bytes and 416,676 decoded CSS bytes, totaling 330,291 encoded JS plus CSS body bytes. One fresh context per width and a short observation window. No interaction latency sample or field percentile. The first load includes possible server warm-up.

| Width | FCP ms | LCP ms | CLS rounded |
|---|---:|---:|---:|
| 1440 | 624 | 752 | 0 |
| 1024 | 88 | 264 | 0.0070 |
| 768 | 88 | 264 | 0.0003 |
| 390 | 76 | 184 | 0.0373 |
| 320 | 72 | 188 | 0.0006 |

The [previous Astryx report](../astryx/ASTRYX_INTEGRATION_REPORT.md) compared complete uncompressed chunk inventories, 902,461 and 1,424,065 bytes. Those include assets beyond a single route. Compare like metrics only.
