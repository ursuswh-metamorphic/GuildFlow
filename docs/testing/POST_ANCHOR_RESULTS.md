# Post GitHub-source anchor verification — 2026-12-02

Actual public transaction: [0x910c8064af0763442c5cf681baefdadd4eb4bd0b6c00d415e4cf990ec822e969](https://explorer-test.qday.info/tx/0x910c8064af0763442c5cf681baefdadd4eb4bd0b6c00d415e4cf990ec822e969). One additional owner-authorized evidence anchor; original 25 transactions preserved. Actual fee 0.000079298 tQDAY, zero token transfer. Separate [journal](github-aevum-anchor.json), [independent verifier](github-anchor-independent.json).

| Executed command/scope | Actual outcome |
|---|---|
| `node docs/testing/live-github-acceptance.cjs confirm-anchor` | Real API confirmation; independent canonical receipt/code/calldata/event/state/Merkle verification PASS; protected settlement unchanged |
| `node docs/testing/live-github-acceptance.cjs disconnect` | Project grant inactive, fresh import rejected 409 GITHUB_DISCONNECTED, confirmed evidence preserved; App installation unchanged |
| `node docs/testing/post-anchor-conservation.cjs` | Fresh canonical-block balances reconcile all 5 tUSD8 and original 1 tQDAY minus cumulative fees; escrow/allowance zero |
| Backend `GUILDFLOW_TEST_DATABASE_URL=<local PG> GUILDFLOW_RUN_CHAIN_E2E=1 .venv/Scripts/python.exe -m pytest -q` | **193 passed, one Starlette deprecation warning, 417.00s, no skips**; [log](p0-post-anchor-python.txt). Actual local PG/SMTP/Anvil, not public broadcasts |
| `npm test` | **66 passed**, zero failed/skipped; [log](p0-post-anchor-node.txt) |
| `npm run test:contracts` | **50 passed**, zero failed/skipped, including fuzz/invariants; [log](p0-post-anchor-contracts.txt) |
| `npm run check:generated`, `npm run typecheck`, `npm run format:check` | PASS |
| `npm run build`; `ruff check backend`; `ruff format --check backend` | PASS; production Next build completed, all 101 Python files formatted |
| `GUILDFLOW_QA_GITHUB=1 node docs/testing/aevum-browser-read.cjs` | Actual authenticated proof UI at 1440/768/390: 3 screenshots, zero axe/page errors/overflow, no chain writes; [report](github-anchor-browser-read.json) |
| Owner MetaMask bind | Backend verified active 44005 binding and used nonce; [report](browser-wallet-binding-20261202.json) |
| Wrong-network browser test | Manual owner-reported PASS; no independent UI capture; [scope](browser-wallet-wrong-network-20261202.json) |

Counts are independent suite results and must not be added to earlier checkpoints. First full-Python launch hit an automatic approval-review timeout before execution; permitted retry completed. No security settings were changed.

Financial state: **2 = 1.6 paid + 0.4 refunded**, outstanding/escrow/client allowance zero. Total token balances 5 tUSD8; cumulative fees 0.007086883 tQDAY; remaining native across seven wallets 0.992913117 tQDAY. [Pinned-block evidence and journal basis](post-anchor-conservation.json).

P0 remains PARTIAL: new webhook receiver delivery/dedup receipt, App installation-level revocation, complete real extension EIP-712/transaction/replacement/account-switch cases, hosted operations and final release CI remain open. Local project repository integration is intentionally disconnected after its acceptance test; future collection needs owner reauthorization. No AI implementation started.
