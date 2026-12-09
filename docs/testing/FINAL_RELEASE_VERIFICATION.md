# Final release verification — partial acceptance

10 December 2026 ICT. Starting SHA `ce237f91cfd9e7f124332ba23469dcd00cdc0918`. Implementation `80c906f1a687de6a1cd7913a44d154fd4adbaf2b` passed [independent CI 48369220699](https://github.com/ursuswh-metamorphic/GuildFlow/actions/runs/48369220699). The [CI metadata](final-release-ci.json) records its exact checked SHA; subsequent error-copy/release-helper changes require their own exact run. This is not a completion certificate.

| Command / environment | Actual result |
|---|---|
| `node docs/testing/run-intelligence-tests.cjs --full --stage --isolated-chain` | **270 passed**, one Starlette/httpx deprecation warning, **550.68s**. PostgreSQL isolated schemas, actual SMTP and disposable Anvil 8547; model/RPC doubles where named. [Log](phase4-full-python.txt) |
| `node docs/testing/run-intelligence-tests.cjs` | **42 passed**, 24.28s, warning; included in full run. [Log](phase4-python.txt) |
| `python -m pytest tests/test_acceptance_budget.py -q` | **4 passed**, 0.05s; included in full run |
| `powershell -File docs/testing/final-node-check.ps1 -Task test` | **69 passed**, no failed/skipped. [Log](final-test.txt) |
| Same helper `-Task test:contracts` | **50 passed**, no failed/skipped; 256-run fuzz cases, 128-run/4096-call invariants. [Log](final-test-contracts.txt) |
| Same helper `-Task test:design` | **37 passed**, 35.9s. Historical concept fixtures/responsive keyboard states; not authenticated live-model or extension payment acceptance. [Log](final-test-design.txt) |
| Same helper `-Task audit` | npm **zero known vulnerabilities**. [Log](final-audit.txt) |
| `powershell -File docs/testing/phase4-node-check.ps1 -Task check:generated` | Passed after regenerating the additive claim fields. The first current-schema check correctly found stale OpenAPI/types; regenerated files then stabilized |
| Same helper `-Task typecheck`, `-Task build`, `-Task format:check` | Passed current source and generated types; production Next build and Solidity format |
| Pinned NTFS Python `-m ruff check backend`, `-m ruff format --check backend` | Passed; **137 files formatted** in latest check |
| `node docs/testing/final-aevum-read.cjs` | **26 canonical receipts**, matching runtime bytecode/bindings, **2 tUSD8 = 1.6 paid + 0.4 refunded**, zero held/outstanding/allowance. Snapshot block **5298433**. [Fresh RPC evidence](final-aevum-read.json). Zero broadcasts |
| Frozen production dependency export; `uvx --from pip-audit==2.10.1 python -m pip_audit -r docs/testing/final-requirements.txt --no-deps --disable-pip --format json --output docs/testing/final-python-audit.json --progress-spinner off` | **52 packages, zero known vulnerabilities**. Launcher initially blocked by Windows Application Control; Python module entry point succeeded without policy change. Warnings about no hashes/no dependency resolution retained; pinned export used, no fixes/upgrades applied. [JSON](final-python-audit.json) |
| Clean remote clone; `docker compose -f compose.release.yaml up -d --build`; `--profile seed run --build --rm --no-deps seed` | Locked install, migrations 0→0009, actual SMTP authentication, five signatures, 17 local seed action receipts plus four constructors, complete protected settlement. [Seed](final-release-demo-seed.json), [readback](release-demo-verification.json). Local 31337/MOCK; no copied owner env/deps/database |
| Same fresh clone `down` then `up -d`; `python -m scripts.verify_release_demo` | Same project, signatures, **2 = 1.6 paid + 0.4 refunded**, zero outstanding; three decrypted snapshot hashes and Merkle paths recomputed. Shared canonical proof primitive, not an independently implemented Merkle algorithm. [Restart](final-release-restart.json) |
| `node docs/testing/final-product-browser.cjs` | **30 actual authenticated local screens**, 1440/768/390, zero axe WCAG A/AA/page errors/overflow. No rendering interception, wallet, model or financial mutation. [Report](final-product-browser.json) |
| Same helper `--aevum-readonly` | **Nine actual Aevum read-only screens**, same widths/checks, including retained failed-model job, evidence and settled ledger. [Report](final-aevum-product-browser.json) |
| `node docs/testing/final-history-preservation.cjs` | All eight original financial/evidence history table digests/counts match migration-0009 baseline after local QA image refresh. [Evidence](final-history-preservation.json) |
| `python -m scripts.publication_scan` | Latest [limited scan](final-publication-scan.json) records exact revision/counts; zero pattern/exact-known-config candidates. Current tracked/unignored plus all reachable local-ref blobs scanned, no matching bytes printed. Not proof every arbitrary secret/private datum is absent |

## Preserved failures

- Real synthetic model namespace failure, schema HTTP 400, unnecessary intervention and the structurally valid but semantically inadmissible steering-committee option remain under `docs/ai/runs/final-*`.
- Actual project HTTP 413 is recorded in [final-project.json](../ai/runs/final-project.json). No complete project success.
- Initial release-tools build lacked OS CA certificates; installed CA certificates, retained TLS verification, then Docker build passed.
- Initial local seed omitted an upload idempotency header. Actual API rejected it; [partial readback](release-demo-initial-failure.json) preserves five signatures and 2 mock units funded, with no fabricated evidence. Script fixed; only these new isolated synthetic volumes reset.
- Initial Windows contract harness treated a Foundry stderr warning as a terminating PowerShell error. Native exit-code handling corrected; 50 actual tests subsequently passed. The warning remains in the log.
- Profile-only seed reused a stale image; shared API image and explicit `run --build --no-deps` corrected it. Artificial Anvil fast-forward was rejected as RPC_STALE; real confirmations/wall-clock challenge wait replaced it without relaxing freshness. [Failure](release-demo-clock-failure.json). Only new synthetic release volumes reset.
- Browser navigation/mobile/issue-selection locators and normal login rate-window handling were corrected. Actual transient skip-link contrast **1.44:1** failed axe; removing its color transition produced immediate accessible focus colors, then 30 screens passed. Aevum alert exact-text locator initially matched only one sentence of a longer alert; corrected nine-screen rerun passed. Failure reports remain committed.

## Pending final gates

Fresh-clone functional seed/restart, actual authenticated responsive screens and production dependency checks are now verified above. Current implementation CI must match the recorded exact SHA; documentation-only follow-ups do not retroactively change it. Original Anvil/database history is preserved. The separately authorized four-call project follow-up is unused and waits until after **10 December 21:51:41.533 ICT**; no quota bypass. Complete real-project AI/human proposal, actual browser extension payment/recovery, off-host recovery/retention, public hosting/license/publication/video/submission remain separately bounded. [Release report](../FINAL_RELEASE_REPORT.md).
