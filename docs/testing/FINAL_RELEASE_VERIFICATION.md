# Final release verification — ongoing

10 December 2026 ICT. Starting SHA `ce237f91cfd9e7f124332ba23469dcd00cdc0918`; tested AI slice `2a880aef98691f52d51e59c39c43fed1d48a4363` passed [independent CI](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/48354861780). Later current-source checks below require a new exact-SHA CI result after commit. This is not a completion certificate.

| Command / environment | Actual result |
|---|---|
| `node docs/testing/run-intelligence-tests.cjs --full --stage --isolated-chain` | **270 passed**, one Starlette/httpx deprecation warning, **550.68s**. PostgreSQL isolated schemas, actual SMTP and disposable Anvil 8547; model/RPC doubles where named. [Log](phase4-full-python.txt) |
| `node docs/testing/run-intelligence-tests.cjs` | **42 passed**, 24.28s, warning; included in full run. [Log](phase4-python.txt) |
| `python -m pytest tests/test_acceptance_budget.py -q` | **4 passed**, 0.05s; included in full run |
| `powershell -File docs/testing/final-node-check.ps1 -Task test` | **69 passed**, no failed/skipped. [Log](final-test.txt) |
| Same helper `-Task test:contracts` | **50 passed**, no failed/skipped; 256-run fuzz cases, 128-run/4096-call invariants. [Log](final-test-contracts.txt) |
| Same helper `-Task test:design` | **37 passed**, 35.6s. Historical concept fixtures/responsive keyboard states; not authenticated live-model or extension payment acceptance. [Log](final-test-design.txt) |
| Same helper `-Task audit` | npm **zero known vulnerabilities**. [Log](final-audit.txt) |
| `powershell -File docs/testing/phase4-node-check.ps1 -Task check:generated` | Passed after regenerating the additive claim fields. The first current-schema check correctly found stale OpenAPI/types; regenerated files then stabilized |
| Same helper `-Task typecheck`, `-Task build`, `-Task format:check` | Passed current source and generated types; production Next build and Solidity format |
| Pinned NTFS Python `-m ruff check backend`, `-m ruff format --check backend` | Passed; **136 files formatted** at that checkpoint |
| `node docs/testing/final-aevum-read.cjs` | **26 canonical receipts**, matching runtime bytecode/bindings, **2 tUSD8 = 1.6 paid + 0.4 refunded**, zero held/outstanding/allowance. Snapshot block **5298433**. [Fresh RPC evidence](final-aevum-read.json). Zero broadcasts |
| `python -m scripts.publication_scan` | Current 787 files / 1150 reachable blobs, zero pattern/exact-known-config candidates at that checkpoint. [Limited scan](final-publication-scan.json). Rerun after final artifacts |

## Preserved failures

- Real synthetic model namespace failure, schema HTTP 400, unnecessary intervention and the structurally valid but semantically inadmissible steering-committee option remain under `docs/ai/runs/final-*`.
- Actual project HTTP 413 is recorded in [final-project.json](../ai/runs/final-project.json). No complete project success.
- Initial release-tools build lacked OS CA certificates; installed CA certificates, retained TLS verification, then Docker build passed.
- Initial local seed omitted an upload idempotency header. Actual API rejected it; [partial readback](release-demo-initial-failure.json) preserves five signatures and 2 mock units funded, with no fabricated evidence. Script fixed; only these new isolated synthetic volumes reset.
- Initial Windows contract harness treated a Foundry stderr warning as a terminating PowerShell error. Native exit-code handling corrected; 50 actual tests subsequently passed. The warning remains in the log.

## Pending final gates

Clean remote clone installed locked Node/Python dependencies without copied folders, env files or databases. Full fresh-checkout Docker seed, authenticated responsive screens, current Python advisory scan, exact final implementation CI and final publication review are still pending. The original Anvil/database history is not reset. The separately authorized four-call project follow-up waits for the normal daily window; no quota bypass. Actual browser extension payment/recovery, human proposal acceptance, public hosting/license/publication/submission remain separately bounded.
