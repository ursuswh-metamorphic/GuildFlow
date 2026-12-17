# Integration decision · 17 December 2026

Only the preservation of link provenance in the advisory composition request is accepted. service.py mediation_analysis used to drop the entire path, making an inferred association indistinguishable from a recorded allocation of the same length in the how projection. The server and the existing UI retain full witnesses (apps/web/components/intelligence-workspace.tsx, Impact paths). Every projected witness now carries linkBasis. A nonempty path composed entirely of STORED_PROJECT_LINK edges gives STORED_ONLY. Any candidate or missing provenance gives UNVERIFIED. Both are downstream of a model-selected seed. This is a distinction of provenance, never a semantic guarantee.

Paired regression in [before](runs/pipeline-v1.json) and [after](runs/pipeline-v2.json), mode normal. Before, both parties had only DIRECT and their ID. After, the actual mock HTTP payload distinguishes them. Identical projections for extract, ground and when. How request grows 6424 → 6646 bytes in that case, 4 mock requests both times. Large contexts may hit existing limits sooner. No live latency or quality claim. No new data source, persistence, public schema, UI, index, contract, migration or authority. Existing generated types already include edge provenance. Changes are advisory only.

provider.py increments the shared prompt version from 16 to 17. In-flight version-mismatched jobs fail closed and prior assessment preview fingerprints must be refreshed. No automatic replay or reuse of consent. Rollback by reverting the projection and prompt changes together, respecting current version checks. Preserve immutable observations. Model-backed integration and UX expansion remain pending review.

## Local engineering log

Clean offline baseline 286 passed, 157 skipped, one warning. Targeted tests on the initial projection and instrument 48 passed, 14 skipped. Expanded controls 22 passed. Final Windows backend virtual environment with no chain E2E, executor or test DB variables, python -m pytest -q --disable-warnings, 308 passed, 157 skipped, one warning in 19.30 seconds. Ruff initially reported nested closure, length and import order violations. Corrected before handoff.

The existing node_modules is incomplete. npm test initially failed all 10 suite processes, npm run test:contracts could not load Foundry const.mjs, npm run typecheck lacked tsc and check:generated hit a uv cache permission error. These attempts provide no passing JS, Solidity or schema result. Use a clean locked installation and exact revision CI for independent verification.
