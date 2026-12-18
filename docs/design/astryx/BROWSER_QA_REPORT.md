# Browser acceptance and test evidence

Local Chrome against the compiled Next server on 127.0.0.1:3197. Captures use 1440×900, 768×900 and 390×844. Each linked comparison puts the original at left and implementation at right for the same role and seeded scenario. Identifiers and timestamps in the PostgreSQL fixture regenerate between runs. Images are viewport captures, not full scroll transcripts.

| Journey | Desktop | Tablet | Phone |
|---|---|---|---|
| landing | [1440](compare/landing-1440.jpg) | [768](compare/landing-768.jpg) | [390](compare/landing-390.jpg) |
| dashboard | [1440](compare/dashboard-1440.jpg) | [768](compare/dashboard-768.jpg) | [390](compare/dashboard-390.jpg) |
| work | [1440](compare/work-1440.jpg) | [768](compare/work-768.jpg) | [390](compare/work-390.jpg) |
| agreement | [1440](compare/agreement-1440.jpg) | [768](compare/agreement-768.jpg) | [390](compare/agreement-390.jpg) |
| memory | [1440](compare/memory-1440.jpg) | [768](compare/memory-768.jpg) | [390](compare/memory-390.jpg) |
| evidence | [1440](compare/evidence-1440.jpg) | [768](compare/evidence-768.jpg) | [390](compare/evidence-390.jpg) |
| escrow | [1440](compare/escrow-1440.jpg) | [768](compare/escrow-768.jpg) | [390](compare/escrow-390.jpg) |
| dispute | [1440](compare/dispute-1440.jpg) | [768](compare/dispute-768.jpg) | [390](compare/dispute-390.jpg) |
| activity | [1440](compare/activity-1440.jpg) | [768](compare/activity-768.jpg) | [390](compare/activity-390.jpg) |
| inbox | [1440](compare/inbox-1440.jpg) | [768](compare/inbox-768.jpg) | [390](compare/inbox-390.jpg) |
| settings | [1440](compare/settings-1440.jpg) | [768](compare/settings-768.jpg) | [390](compare/settings-390.jpg) |
| client-home | [1440](compare/client-home-1440.jpg) | [768](compare/client-home-768.jpg) | [390](compare/client-home-390.jpg) |
| proof | [1440](compare/proof-1440.jpg) | [768](compare/proof-768.jpg) | [390](compare/proof-390.jpg) |
| client | [1440](compare/client-1440.jpg) | [768](compare/client-768.jpg) | [390](compare/client-390.jpg) |
| resolver | [1440](compare/resolver-1440.jpg) | [768](compare/resolver-768.jpg) | [390](compare/resolver-390.jpg) |

[Original](baseline/) · [First review](cycle1/) · [Second review](cycle2/) · [Final](final/) · [Proposal](final/proposal-390.png) · [Complete submission](final/client-ready-390.png) · [Large values](stress/client-390.png)

## Coverage by transport

- FastAPI TestClient and temporary PostgreSQL 17. Run GF_BROWSER_MEMORY=1 with python -m pytest -q tests/test_browser_memory.py after starting the built workspace. The test uses its own authenticated lead and real request handlers under a strict allowlist. It reads a saved fixture citation with analysis disabled, corrects the requirement, posts a completion request, filters activity, follows the original via Enter, marks personal notifications individually and in bulk, opens revision history and uploads synthetic UTF-8 evidence. It asserts readback and that the original analysis is unchanged. No external model. The transport bypasses public TLS, true browser cookie negotiation and wallet extensions.
- node scripts/ux-roles.mjs final and node scripts/ux-roles.mjs stress. Intercepted API fixtures for landing, client and resolver are explicitly synthetic, including the balance and version. Review a delivery, Escape back to its trigger, inspect the submission, block acceptance without review facts, refresh to complete facts, attempt preparation, handle a simulated RPC 503, inspect a proposed scope change, inspect the assigned dispute and its versioned option. The proof dialog is a source-inspection test. This browser does not claim proof verification, signing, a mined acceptance or a payout. The separate existing Anvil integration suite exercises agreement and actual escrow acceptance with synthetic signers.
- Automated axe tags wcag2a, wcag2aa, wcag21a and wcag21aa, document width, status clipping in the role suite, reduced motion, mobile menu keyboard close and focus return. A clean automated run is not manual assistive technology acceptance. Very long project names remain fully readable by wrapping and can push the next action below the fold. No physical-device touch, high-zoom matrix, user study or live wallet test.

## Regression record

- Original production browser run passed one test, one warning in 15.23 s. Cycle 1 passed in 19.48 s. Cycle 2 added the evidence upload and passed in 23.69 s. The bridge reports a Starlette TestClient deprecation warning. The first server launch used the wrong package path. The runner now starts Next from its web workspace. The first axe harness needed an explicit BrowserContext. These were harness failures. The first role fixture was also missing the root and deadline. This became an explicit negative test.
- npm test initially reported 61 passes and 8 failures due to missing contract build output. npm run test:contracts rebuilt the artifacts with 50 passed across seven suites. npm test then passed 69. npm run check:generated succeeded for OpenAPI, protocol types, ABI and vectors. npm run test:design passed 37 in 41.0 s for the earlier gallery. Its generated historical screenshots were restored from byte-verified originals in the isolated checkout. Historical files are unchanged in Git. The gallery suite is separate from the new browser tests.
- npm audit --audit-level=moderate reported zero vulnerabilities. npm run typecheck and npm run build passed. [Astryx diagnostics](doctor.txt) include warnings. The first large-value run exposed an ellipsized SUBMITTED badge despite no page overflow. The final status uses a non-shrinking wrapper and its own line when required.

## Local final pass

After the status wrapping fix the FastAPI browser case passed in 17.49 s with one TestClient deprecation warning. The client and resolver script and its stress variant logged no role errors. The standard run covers 51 viewport captures across the two transports. Another 21 stress captures use very large integer amounts, a long title, a 32-byte milestone ID and lengthy summary. No axe violations or page overflow were recorded in the tested views. A second clean run can be reproduced with the commands above. CI runs the standard role case and the real-service contributor case. Use [branch checks](https://github.com/ursuswh-metamorphic/GuildFlow/actions/workflows/ci.yml?query=branch%3Afeature%2Fastryx-ui-ux) for the current implementation SHA. Local results do not imply remote success.
