# Verification · 18 December 2026

Local Windows, Node 22.14, Chrome, Next production builds, PostgreSQL 17.4 isolated cluster on loopback with ephemeral test schemas. The production application uses existing endpoints. The browser harness controls the responses or uses the test client. All review records are synthetic.

| Command in V2 unless stated | Result |
|---|---|
| npm ci --ignore-scripts --prefer-offline --no-audit --no-fund, uv sync --frozen in backend | Locked baseline dependencies installed. Offline npm ci also rebuilt the clean QA checkout |
| npm run test:contracts | 50/50 across seven suites, including invariants. Forge logged optional selector probes |
| npm test | 69/69 |
| npm run format:check, npm run check:generated | Passed. Solidity formatting, OpenAPI, protocol types, vectors and ABI current |
| npm run typecheck, npm run build | Passed. Next 16.4.6. No separate web lint or formatter script is declared |
| npm audit --audit-level=moderate | 0 reported before and after dependency removal |
| npm run test:design -- --output=test-results/gallery | 37 passed in 41.9s. This suite tests the historical design gallery. Restored the 28 changed historical images from the unchanged baseline checkout |
| backend with local GUILDFLOW_TEST_DATABASE_URL, uv run --frozen python -m ruff check . and uv run --frozen python -m ruff format --check . | Passed, 241 formatted files |
| Same backend, uv run --frozen python -m pytest -q -rs | 540 passed, 5 skipped, one Starlette warning, 303.89 s. Local skip list includes browser bridge, executor, two payment tests and registry. Docker Desktop inactive. Separate Anvil, SMTP and container recovery remain CI checks |
| Same backend with GF_BROWSER_MEMORY=1 and GF_PHASE=after, uv run --frozen python -m pytest -q tests/test_browser_memory.py | 1 passed in 38.60s with one Starlette deprecation warning. Also passed on Astryx and the first review |
| node scripts/ux-roles.mjs before, after, stress (one argument each) | Successful with empty error lists for public entry, client and resolver. Serve Astryx on 3198 for before, V2 on 3197 otherwise. Stress uses large integer, long hash, project and summary. The CI argument runs the standard route and dialog smoke |
| node scripts/v2-trials.mjs | 120/120 changed views, zero captured errors, horizontal overflow or axe violations on the checked expanded views |
| node scripts/v2-performance.mjs before and after | Run each on port 3197 with the corresponding build. See [timing and byte counts](benchmarks/results.md) |

## What was checked

[Before](screenshots/before/) and [after](screenshots/after/) have 90 images each. [Extreme values](screenshots/stress/) has 35. Widths 1440, 1024, 768, 390 and 320. See [paired gallery](screenshots/README.md). Browser checks cover axe WCAG 2/2.1 A and AA tags, page overflow and role status clipping. No reported violations in these scans. Client walkthroughs navigate and reveal six records at each width. Other role journeys resize after interaction.

- Enter and Escape on the menu, dialog focus return, disabled incomplete acceptance, complete submission, a simulated 503 during preparation, changed comparison order with active v2 preserved, proposal review, unindexed warning, resolver restrictions and case selection.
- Synthetic contributor using FastAPI with analysis off. Read a saved citation, correct it without overwriting it, post discussion, follow the original activity and task history, clear private updates and upload synthetic evidence. Client and resolver runs use intercepted partial API projections. No wallet request, inferred approval or public transaction.
- Independent reviewer caught mobile testnet copy, dark focus and narrow tracking, unavailable funds context, stale provider advice and fabricated evidence acceptance in the old fixture. Corrected all, including GITHUB_PR, token and block fields, and recaptured both builds. Initial test setup failed on an incorrect Next binary location, a Windows-blocked pytest launcher, an obsolete running server returning 500 for a replaced JS chunk, then incomplete array mocks for the expanded discussion exercise. Corrected with workspace Next, python -m pytest, verified server restart, and array responses for assessments, witnesses and execution reviews. Both builds completed the expanded test.

## Boundaries

Review with a real screen reader, physical phone and actual wallet remains outstanding. No real-user, live email login, external GitHub authorization, model, testnet broadcast, field performance or production reliability claim. Extreme titles wrap and may push decisions below the fold. Only loaded versions can be compared. The scripts measure selected task paths, not every error combination. Founder review required before merge or publication.

## Additional onboarding regression

With the built V2 server on 3197, run `node scripts/v2-onboarding.mjs`. Five widths passed pending session, sign-in form, synthetic email request, expired credential, successful retry, empty workspace and declined project access. The denied view exposed neither a balance nor an acceptance action. Its axe checks and page width passed. An initial role-only alert query also matched Next's route announcer. Scoping the locator to the application error paragraph fixed the test. All responses are intercepted, with no actual email delivery.

A whole-branch git diff --check also flagged trailing blank lines in the standalone A and B HTML after the measurements. Removed only the extra newline in each. The file sizes reported in trials.json reflect the measured revisions.
