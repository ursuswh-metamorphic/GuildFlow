# Implementation and replay

Baseline 14a5d2d. Rubric b0ac878. Research, prototypes and baseline evidence 6e80899. Only presentation code in apps/web changed. D1 covered case fields, allocation, terms and proposal comparison. D2 integrated workspace and intelligence. D3 extended the fixture harness. D4 checked measurement boundaries and challenged selection state. See [debate](07_MULTI_AGENT_DEBATE_LOG.md).

| Area | Change or retained contract |
|---|---|
| Landing and entry | Retain approved branding and email flow. Exercise retry, empty state, project denial, rejected wallet connection, project and invite writes. |
| Client and contributor | Route submitted work to acceptance. Read the funded agreement for the matching milestone. Keep missing evidence, provenance and acceptance distinct. |
| Terms | Classify fields explicitly. Show UTC deadlines, prior budget and timeout allocation. Highlight wording with shared prefix and suffix. Long unrelated edits may highlight a large middle passage. |
| AI | See [draft recovery](11_AI_EXPERIENCE_DESIGN.md). |
| Ledger and resolver | Reconcile totals with integers, compare statements and criteria, show missing dates, preserve citations and reset on share change. |
| Signatures | Incomplete records on an active version carry a separate explanation. A count cannot determine activation. |

## Checks

Run npm ci with the lockfile, npm test, npm run typecheck, npm run check:generated and npm run build. Node 22.14.0 on Windows. 69 tests passed, types and generated artifacts matched. Repeated typecheck and production build after extracting Exact. The project has no standalone root lint command. Use git diff --check for patch whitespace.

Use a separate checkout of 14a5d2d with its own npm ci and build. Serve its apps/web via next start on 127.0.0.1 port 3198, integrated build on 3197. Use local Chrome. Execute sequentially from the V2.2 root in PowerShell.

```powershell
$env:FRESH='1'
$env:PROBE_ONLY='1'
node scripts/ux-roles.mjs base-fresh-stress
Remove-Item Env:PROBE_ONLY
node scripts/ux-roles.mjs base
node scripts/ux-roles.mjs after-stress
node scripts/ux-roles.mjs after
node scripts/lead22.mjs
node scripts/v2-onboarding.mjs
foreach ($i in 1,2,3) { node scripts/v2-performance.mjs after-$i }
node scripts/paired22.mjs
node scripts/summarize22.mjs
```

To repeat historical base-1 through base-3, run v2-performance.mjs with base-$i while the baseline alone occupies 3197. For the bridge, configure GUILDFLOW_TEST_DATABASE_URL for disposable PostgreSQL only. In backend set GF_BROWSER_MEMORY=1 and GF_PHASE=after, then run uv run --frozen python -m pytest -q tests/test_browser_memory.py against the integrated server. Browser traces contain synthetic data. Keep any new traces from authenticated environments private.

## Final regression replay

Round 10 repeated npm test (69 passed), npm run typecheck, npm run build, both role suites, onboarding and lead checks. PostgreSQL passed once in 46.69 s with the Starlette TestClient httpx deprecation warning. The initial npm run test:design -- --output=test-results/design22 invocation lost the output argument in PowerShell. Stopped it after default temporary output cleanup removed scratch logs. The extracted results, screenshots and traces under this report were already saved. Use node node_modules/@playwright/test/cli.js test --output=test-results/design22 to isolate the output. This passed 37 of 37 legacy checks in 46.2 s. The legacy suite refreshes docs/design/qa snapshots, so use a separate checkout when preserving those images. Keep temporary PostgreSQL data outside Playwright output folders in future runs.
