# Fresh-clone installation and smoke — 2026-12-02

Cloned the remote review branch into a new NTFS directory, `C:/Users/USER/AppData/Local/Temp/GuildFlow-clean-b55cb9a`, using `git clone --depth 1 --single-branch --branch foundation/phase-0 https://github.com/ursuswh-metamorphic/GuildFlow.git`. Revision **b55cb9a534547c9317c6269308e8c1b63758942d**. No copied node_modules, virtual environment, private environment files, keystores or App credentials. Existing live services/data were unchanged. Final clone `git status --porcelain` was empty.

| Actual command, from this clone | Result |
|---|---|
| `npm ci --script-shell=C:/Progra~1/Git/bin/bash.exe` | PASS: 118 packages installed, 122 audited, zero known vulnerabilities; 28s |
| Backend `uv sync --frozen` | PASS: new CPython 3.12.2 environment, 66 packages installed |
| `npm run test:contracts` | PASS: Solc 0.8.30 compilation, 50 tests, zero failed/skipped, fuzz and stateful invariants; expected selector-discovery warnings retained in console |
| `npm test`, after contract compilation | PASS: 69 tests, zero failed/skipped |
| Backend `uv run --frozen python -m pytest tests/test_github_redelivery_operator.py tests/test_metamask_preparation.py -q` | PASS: 9 tests, one existing Starlette warning, 0.12s; targeted only |
| `npm run check:generated` | PASS: OpenAPI, types, ABIs and golden vectors unchanged |
| `npm run build` | PASS: production Next.js build, TypeScript and route generation |

Initial smoke ordering was wrong: `npm test` before contract compilation produced **61 pass / 8 fail**, with missing `contracts/out/AgreementRegistry.sol/AgreementRegistry.json` (and EvidenceRegistry) errors. Following README's contract-first order fixed those failures without changing source/tests. Initial `uv run --frozen pytest ...` hit Windows application-control error 4551 on the generated launcher. Running the installed module through Python passed; no application-control setting or security policy was changed. README now states both points explicitly.

This verifies fresh installation, compilation and the stated smoke tests on the existing Windows machine. It is not a fresh-host full application/SMTP/DB/browser demonstration or public hosting acceptance. Complete integration tests ran separately in a clean GitHub Actions checkout with PostgreSQL, Mailpit and Anvil: [actual successful CI metadata](webhook-wallet-ci.json), [run 46859786468](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/46859786468). No counts are inferred from CI metadata, and repeated runs are not added together.
