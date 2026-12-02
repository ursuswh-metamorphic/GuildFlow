# Final P0 remaining-work checklist

Baseline: 3a5255939c111f08d666ce0ddafc1c0cad09f653. Existing Aevum contracts, six wallets and terminal settlement history must be preserved. AI implementation is excluded. This checklist is not a completion certificate.

| Workstream | Verified baseline | Remaining gate |
|---|---|---|
| A GitHub | Actual OAuth/grant, numeric author mapping, SOURCE_VERIFIED snapshot/hash, dedup import, Merkle proof, public anchor, project-disconnect rejection/preserved proof and fresh webhook retry/durable dedup PASS | Project intentionally disconnected after its test; reauthorize only for new imports. App uninstallation not tested |
| B Browser wallet | Bind/EIP-712 backend-verified; Cancel screenshot PASS; network/account switch and disconnect/reconnect owner-reported PASS. Explicit nonce-bound replacement API/history and responsive recovery fixtures implemented/tested | Actual extension transaction/balance/replacement acceptance; manual hash recovery is distinct from automatic discovery; no keystore import |
| C Acceptance | Latest complete local run 224 Python/69 Node/50 Solidity passed, generated/type/build/Ruff/format passed; preceding f1d0179 CI success | This implementation's CI and remaining live/manual limitations; targeted 43 are included in 224, not added |
| D Security | Proxy and EIP-712 wire defects fixed with regressions; ws advisory patched, fresh npm audit zero; history scans/local isolated restore passed | Hosted retention/rotation/off-host recovery and remaining browser transaction acceptance |
| E Modern Guild | 24 final responsive screenshots plus six actual-chain role views; zero axe/page errors/overflow | Complete populated live GitHub and extension/manual assistive-technology acceptance |
| F Operations | Local Docker, hosted fail-closed render, isolated local restore and fresh remote-clone dependency/build/contract/Node/targeted-Python smoke passed | Fresh-host full demo boot; hosted TLS/SMTP/DB/off-host backup/load tests; no public exposure without approval |
| G Agent readiness | Generated API inventory including explicit replacement readback, trust boundaries and minimal context/approval proposal documented | No Agent runtime implementation is authorized |
| H Submission | Starter Guide V2 read; Git build-window dates checked; README/runbooks updated | Owner license/team/eligibility decisions, stranger demo access; no submission |

No repeat OAuth, bind or EIP-712 action is needed for the completed cases. Remaining wallet transactions need owner extension signing after a concrete test plan. Local Mailpit is now localhost:28025; the isolated webhook's current origin/checks are in webhook-current.json. A Quick Tunnel lasts for one process lifetime; restart-stable named tunnels need Cloudflare account authentication. No new App or wallet-keystore regeneration is needed. Public application deployment/public hostname purchase remain unauthorized.
