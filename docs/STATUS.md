# GuildFlow status — 2026-11-29 ICT

**First backend/registry vertical slice implemented and locally verified.** Review branch: `foundation/phase-0`; remote: https://github.com/ursuswh-metamorphic/GuildFlow.git. Starting revision: `7c506f1bfad0281226ec4f54e814dcb4f335865c`. Registry/tooling: `fe95797409b0335a01f6054dc3e8514cb3a2c8db`; complete backend/shared implementation: `3a20e1af6a0bf7529d6a0e559702a64edebd908b`. G0 remains partial; G1 and G-DESIGN remain open. No production UI, Aevum transaction, escrow or complete financial application is claimed.

## Completed

- Recorded the owner's C01/D01 approval in ADR 0001 and specs 04/05/07: immutable candidate UUIDs, partial uniqueness for live candidates, unique activated project/version pairs, and prevHash equal to the prior active manifestHash (zero for v1). PostgreSQL guards preserve frozen payloads, terms, signatures, confirmed facts and activated parties.
- Implemented SMTP one-use authentication, hashed session/token storage, secure cookies, origin/CSRF checks, durable rate limits, logout and session-bound EOA wallet binding/revocation. No user key storage or login bypass.
- Implemented guilds, targeted invitations, membership/admin roles, last-admin protection, private projects and explicit client/contributor/resolver roles. Guild membership/admin status grants no implicit private-project access or financial authority.
- Implemented strict complete manifest validation, JCS/keccak/OZ-compatible terms proofs, EIP-712 digest/recovery, immutable freeze, per-party signatures, unsigned activation preparation and verified receipt confirmation. Generated API/protocol TS types, registry ABI and five-signature cross-language fixture updated together.
- Implemented nonupgradeable AgreementRegistry with unanimous signatures including resolver, fixed parties, exact expiry, sequential versions, manifest-hash links and cross-chain/registry/project replay protection. Any relayer may execute; no custody, payment, admin-withdrawal or AI authority.
- Fixed first-activation namespace squatting with a client-prefixed project ID (ADR 0002). No allocation, signer, resolver or timeout authority changed.
- Verified actual Aevum chain/token and full registry constructor by read-only eth_call. MCOPY is unsupported; pinned Solidity 0.8.30 / Paris with compatible OZ 5.4.0 (ADR 0003). Unsigned-deployment and actual-receipt verification workflows cannot sign/broadcast.
- Extended CI for real PostgreSQL + Mailpit + Anvil integration after contract compilation. Added native Foundry exit propagation so a failed native test cannot falsely pass npm/CI. Rebuilt local API/worker and applied migration head 0003.

## Actual validation

**104 pytest passed, 21 Node tests passed, 22 Solidity tests passed.** Solidity includes 512 fuzz runs and two stateful invariants, each 128 runs / 4,096 calls. The complete Python run had zero skipped/failed and one Starlette TestClient deprecation warning.

The local E2E delivered nine real SMTP messages, authenticated/bound five parties, activated v1 and v2 on Anvil through a separate relayer, confirmed receipts and preserved v1. Actual chain-31337 activation hashes:

- v1: `0x2d5fd1b29454e763e0ae44763b65d99c04199c48e27ababa3a3ce723a2e8c17d`
- v2: `0x500a3c8c929d3352e96e2422a9fe7a334000f6450014fbe8982366dcb3d41289`

Anvil was later recreated by a Compose dependency rebuild. These are historical observed local receipts, not persistent/public explorer evidence. Their original deployment is preserved in testing/registry-e2e-deployment.json; fresh current fixtures are separately recorded in testing/registry-local-deployment.json.

Actual Docker HTTP smoke then passed SMTP login/cookie, real-RPC wallet binding, guild/private-project creation and logout revocation. Backend lint/format, frozen installs, generated-artifact drift, TypeScript, Next foundation build, contract format and npm audit passed (0 advisories). Exact commands, failures and evidence: [testing/RESULTS.md](testing/RESULTS.md). UI files did not change; the prior 37-test design QA remains historical and was not rerun. Remote GitHub Actions outcome is unverified.

## Limits / requirements

1. **Aevum wallet/faucet:** only a dedicated public deployer EOA address is needed to prepare an actual unsigned transaction. Owner retains keys and signs locally after deployment authorization. Faucet tQDAY pays gas; registry deployment/activation spends no tUSD8. Later funding needs official tUSD8. No faucet claim, public deployment or Aevum tx occurred. See [deployment workflow](operations/AEVUM_DEPLOYMENT.md).
2. **Amendment safety:** until escrow funded-snapshot checks exist, API amendments preserve all existing scope/milestone terms and can add prospective milestones. This conservative implementation limit does not replace the normative unfunded-amendment policy. Registry hashes cannot enforce prose/funding policy.
3. **Reconciliation:** explicit receipt verification and canonical-block checks exist; continuous importing and automatic reorg recovery do not. Out-of-band activation needs reconciliation before amendment. Two confirmations are a configurable MVP minimum, not proven Aevum finality.
4. **No Aevum escrow:** complete public-chain freeze requires a real escrow target; the local-only placeholder is not a substitute. Registry-only deployment preparation can proceed independently.
5. **Visual gate:** three concepts and draft DESIGN.md remain unapproved; production UI is untouched. Select a direction and approve DESIGN.md before frontend implementation.
6. **Future scope:** escrow/evidence/settlement/disputes, GitHub integration, hosted SMTP/private storage policy, registration/track fit/license and full TC01–21 acceptance remain open. No external message or hackathon submission performed.

## Next steps

Prepare the committed registry deployment for the owner's public test address and actual faucet gas balance. Review/broadcast locally only when authorized; record the real receipt/code hash. Continue the bounded EvidenceRegistry + MilestoneEscrow slice with funded-term, timeout and conservation tests under 05–07/10. Add the funded-state adapter before broader amendments. UI waits for explicit visual approval; keep P1 deferred until the real Aevum P0 flow works.

## Publication

The owner authorized commits and immediate pushes after completed work turns. `git push origin foundation/phase-0` succeeded. Local HEAD and `git ls-remote origin refs/heads/foundation/phase-0` both returned `7f8e0ba5e3f8009600ecf2a73aef78aee65adfd2` for the implementation/report publication. This documentation-only verification follow-up is also committed and pushed; the newest documentation tip is available in Git history. Staged whitespace checks passed and the working tree was clean after the source/report push. Application tests were not rerun for this final prose-only update. GitHub Actions outcome remains unverified; no merge, history rewrite or application deployment performed.
