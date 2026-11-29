# Aevum live integration — 29 November 2026

Owner explicitly authorized testnet-only distribution, deployment and the complete 2 tUSD8 smoke flow using the six existing encrypted keystores. No mainnet use, wallet regeneration or real-money transactions are authorized.

## Verified before signing

- Actual canonical faucet receipts at block 4433663 transferred 1 tQDAY and 5,000,000 base units of official six-decimal tUSD8 to the dedicated deployer. Both receipts succeeded, their blocks matched the canonical RPC and the token Transfer recipient/amount matched exactly. [Receipts and explorer links](aevum-faucet-receipts.json).
- Actual balance check at block 4433977: deployer 1 tQDAY / 5 tUSD8, nonce zero; the other five wallets zero. [Balances](aevum-wallet-balances.json). Official chain 44005 and [token configuration](https://wiki.qday.info/Knowledge/reference/tokens) were rechecked.
- `python -m scripts.aevum_operator --local` passed the complete real local HTTP/API/SMTP/Anvil rehearsal: 26 transactions, consisting of one local mock-token fixture and the 25 planned integration transactions. Three independent JS evidence verifications passed. **2 mock tokens = 1.6 paid + 0.4 refunded; outstanding and escrow token balance zero.** Partial dispute isolation, all-party signing, replay rejection, bounded resolver award and double-payout rejection were checked. [Journal](aevum-local-rehearsal.json), [console](aevum-local-rehearsal.txt), three `local-proof-*.json` files. These are explicitly local receipts, not public Aevum transactions.
- `pytest -q tests/test_aevum_operator.py`: **15 passed**, one existing Starlette/httpx warning. Checks cover immutable runtime matching, wrong-chain/cheat-method refusal, per-transaction and aggregate fee limits, insufficient balances, durable hash-before-broadcast, ambiguous-submission recovery, reorg rejection and malicious API calldata substitution. A synthetic Foundry-shaped V3/scrypt fixture without an address field additionally verifies correct-password unlock, wrong-password MAC refusal, public-address mismatch and unchanged file bytes. [Output](aevum-operator-tests.txt). Ruff passed; parameterized Compose configuration passed.
- First local rehearsal stopped at the expected activation replay revert because `python -m` and an imported exception class had different module identities. Canonical module entry fixed this before any public signing. [First attempt](aevum-local-first-attempt.json). It is not counted as a passing run.

## Measured gas plan

The full local rehearsal supplies actual gas limits. The estimate below doubles those already 20%-buffered limits, priced at the fresh Aevum quote of 1 gwei at block 4435106. It is an estimate, not an Aevum receipt; every actual transaction is estimated again before signing.

| Category | Conservative gas units | Estimated tQDAY fee |
|---|---:|---:|
| Distribution: five native transfers + one token transfer | 375,802 | 0.000375802 |
| Three contract deployments | 10,461,254 | 0.010461254 |
| Complete agreement/evidence/payment/dispute scenario | 5,954,812 | 0.005954812 |
| Total | 16,791,868 | **0.016791868** |

Transfer 0.02 tQDAY to each of client/three contributors/resolver (0.1 total), reserving 0.9 in the deployer before its fees. Transfer exactly 2 tUSD8 to Client, leaving 3 tUSD8 in Deployer. Enforced aggregate fee cap is **0.05 tQDAY**, maximum gas price 5 gwei; cap or insufficient balance stops signing. [Per-role/category estimate](aevum-gas-plan.json).

## Owner-console operator and current gate

The dedicated CLI is separate from FastAPI/worker. Keys unlock in the owner's local process memory only; passwords use native hidden input, never arguments, environment, reports or files. The helper verifies NTFS ACLs and existing public addresses. It exposes no signing server, accepts no arbitrary remote transaction request and never exports keys. Compiled source hashes, dependency lock, Solidity 0.8.30 and Paris metadata are checked before unlock.

The fixed scenario independently rebuilds each activation/approval/funding/anchor/submission/acceptance/dispute/resolution/claim calldata before signing. Public mode is fixed to the official Aevum RPC, chain 44005 and official tUSD8. A durable public journal records the signed transaction hash before broadcast. Confirmation binds sender, nonce, recipient, input, value, gas/fees and canonical successful receipts. Sequential deployment verification also uses the existing independent Node verifier for bytecode and constructor bindings. Existing projects keep their immutable deployments; the smoke creates a fresh project.

Owner launches through Win+R because prior agent-launched consoles were not visible on the desktop:

```text
powershell.exe -NoProfile -NoExit -File "G:\GuildFlow\scripts\run-aevum-integration.ps1"
```

Enter the existing encryption passwords at six hidden prompts. No passwords belong in chat. The authorized CLI then distributes, deploys, configures only local API/worker, signs all five fixed test parties, anchors RECORDED synthetic uploads, funds 2 tUSD8, accepts two shares, isolates the third dispute, observes the real 60-second challenge window, pays the two undisputed shares, resolves the disputed 0.7 share as 0.3 paid/0.4 refunded, claims and checks conservation. All role EOAs are owner-controlled test fixtures, not independent real users.

First owner unlock attempt stopped with EthKeyfileValueError before any transaction (journal contains zero transactions). Existing keystore metadata is supported V3 / aes-128-ctr / scrypt n=8192,r=8,p=1,dklen=32 with no address field. No wallet was regenerated or altered. The operator now classifies a MAC mismatch safely and allows three hidden local password retries; it never trims, guesses or changes a password. Current public deployment/payment gate: **waiting for successful owner-console unlock**. No deployment addresses or successful public payment are claimed at this checkpoint. Public results will be recorded in `aevum-live.json` and verified deployment manifests after actual receipts. P1 remains deferred. GitHub OAuth/source verification and real MetaMask extension UX remain separate pending work.
