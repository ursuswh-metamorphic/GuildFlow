# Final P0 remaining-work checklist

Baseline: 3a5255939c111f08d666ce0ddafc1c0cad09f653. Existing Aevum contracts, six wallets and terminal settlement history must be preserved. AI implementation is excluded. This checklist is not a completion certificate.

| Workstream | Verified baseline | Remaining gate |
|---|---|---|
| A GitHub | Actual OAuth/grant, numeric author mapping, SOURCE_VERIFIED snapshot/hash, dedup import, Merkle proof, public anchor, project-disconnect rejection/preserved proof and fresh webhook retry/durable dedup PASS | Project intentionally disconnected after its test; reauthorize only for new imports. App uninstallation not tested |
| B Browser wallet | Chrome ursuswh wallet bind and real EIP-712 verified by backend; Cancel screenshot PASS; wrong-network/account-switch manual owner-reported PASS | Actual extension transaction/balance/replacement/recovery acceptance; provider fixtures are separate; no keystore import |
| C Acceptance | Latest local complete Python run 193 passed; subsequent Node 69/new Python 9 and fresh-clone Solidity 50 passed; full CI on b55cb9a completed/success | Remaining live/manual limitations; targeted counts are not a complete-suite rerun, later commits have separate CI status |
| D Security | Proxy and EIP-712 wire defects fixed with regressions; ws advisory patched, fresh npm audit zero; history scans/local isolated restore passed | Hosted retention/rotation/off-host recovery and remaining browser transaction acceptance |
| E Modern Guild | 24 final responsive screenshots plus six actual-chain role views; zero axe/page errors/overflow | Complete populated live GitHub and extension/manual assistive-technology acceptance |
| F Operations | Local Docker, hosted fail-closed render, isolated local restore and fresh remote-clone dependency/build/contract/Node/targeted-Python smoke passed | Fresh-host full demo boot; hosted TLS/SMTP/DB/off-host backup/load tests; no public exposure without approval |
| G Agent readiness | 64-operation API inventory, trust boundaries and minimal context/approval proposal documented | No Agent runtime implementation is authorized |
| H Submission | Starter Guide V2 read; Git build-window dates checked; README/runbooks updated | Owner license/team/eligibility decisions, stranger demo access; no submission |

No repeat OAuth, bind or EIP-712 action is needed for the completed cases. Remaining wallet transactions need owner extension signing after a concrete test plan. Local Mailpit is now localhost:28025; the isolated webhook's current origin/checks are in webhook-current.json. A Quick Tunnel lasts for one process lifetime; restart-stable named tunnels need Cloudflare account authentication. No new App or wallet-keystore regeneration is needed. Public application deployment/public hostname purchase remain unauthorized.
