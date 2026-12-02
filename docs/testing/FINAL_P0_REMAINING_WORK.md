# Final P0 remaining-work checklist

Baseline: 3a5255939c111f08d666ce0ddafc1c0cad09f653. Existing Aevum contracts, six wallets and terminal settlement history must be preserved. AI implementation is excluded. This checklist is not a completion certificate.

| Workstream | Verified baseline | Remaining gate |
|---|---|---|
| A GitHub | Actual OAuth/grant, numeric author mapping, SOURCE_VERIFIED snapshot/hash, dedup import, Merkle proof, public anchor and project-disconnect rejection/preserved proof PASS | Fresh webhook delivery/dedup receipt; App installation-level revocation not tested. Project intentionally disconnected after its test |
| B Browser wallet | Dedicated Chrome ursuswh wallet actually bound; wrong-network case manual owner-reported PASS; provider fixtures separate | Actual extension EIP-712/transaction/balance/replacement/account-switch scenarios and independent rejection UI evidence; no keystore import |
| C Acceptance | 181 Python, 66 Node, 50 Solidity passed; TC01–TC21 matrix written | Live/manual limitations explicitly remain in FINAL_P0_ACCEPTANCE.md |
| D Security | Proxy size defect fixed with regressions; history/dependency scans and local isolated restore passed | Hosted retention/rotation/off-host recovery and real OAuth/wallet acceptance |
| E Modern Guild | 24 final responsive screenshots plus six actual-chain role views; zero axe/page errors/overflow | Complete populated live GitHub and extension/manual assistive-technology acceptance |
| F Operations | Local Docker, hosted fail-closed render, isolated local restore passed | Fresh-clone smoke; hosted TLS/SMTP/DB/off-host backup/load tests; no public exposure without approval |
| G Agent readiness | 64-operation API inventory, trust boundaries and minimal context/approval proposal documented | No Agent runtime implementation is authorized |
| H Submission | Starter Guide V2 read; Git build-window dates checked; README/runbooks updated | Owner license/team/eligibility decisions, stranger demo access; no submission |

Owner prompts are pending for GitHub OAuth/repository authorization and a separate browser wallet. No new App or wallet-keystore regeneration is needed. Public deployment/public hostname purchase remain unauthorized.
