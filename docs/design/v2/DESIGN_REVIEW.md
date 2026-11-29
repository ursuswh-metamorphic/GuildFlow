# GuildFlow visual review

Open the [local gallery](http://127.0.0.1:4174/) and use **Direction**, **Screen** and **State** to hold two variables steady while changing the third. Each direction opens the same Northline Studio project. **Reset demo** restores both shares and the original vote. Browser refresh also resets the in-memory fixture.

| Direction | Try the live workspace | Moodboard and proposed tokens |
|---|---|---|
| Collaborative Studio | [Studio desk](http://127.0.0.1:4174/?concept=studio&screen=workspace) | [Studio draft DESIGN.md](studio/DESIGN.md) |
| Editorial Fintech | [The working ledger](http://127.0.0.1:4174/?concept=ledger&screen=workspace) | [Ledger draft DESIGN.md](ledger/DESIGN.md) |
| Modern Guild | [Dispatch board](http://127.0.0.1:4174/?concept=assembly&screen=workspace) | [Guild draft DESIGN.md](assembly/DESIGN.md) |

## A five-minute review

1. Start at **Landing**. Walk through the sample identity, guild, project parties, agreement and client funding. Enter the funded example. All artifacts are synthetic.
2. On **Workspace**, compare the three directions on desktop and at phone width. Change **Role preview** to contributor or client and inspect the next action. Resolver opens the assigned case.
3. Open **Agreement**. Switch between active and proposed M2 terms. Cast Jules’s advisory vote. M1 remains funded under v1 and v2 still needs four signatures.
4. In **Evidence**, filter to recorded uploads. Open the walkthrough, inspect provenance and the separate acceptance fact, then press Escape to return to its row.
5. In **Client review**, inspect the field guide and simulate acceptance. Go to **Escrow**, advance the fixture clock by 24 hours and confirm the fixed payout to Mira. Compare the same confirmation in each direction.
6. In **Resolution**, read both statements. Try an award above 1,800, then enter 1,200. Review the 600 refund to Rowan, record the simulated decision and execute the separate split claim.
7. Use the state control to review loading, empty and read failure. The action inside each state returns to the populated fixture. Use **Moodboard** to inspect the original print, palette, type specimen and money row in each direction.

The review toolbar can open every synthetic role to compare designs. Role previews demonstrate intended product boundaries. The future application must enforce project and resolver authorization on the server. Wallet signatures, actual elapsed chain time, proofs, network confirmation and transaction failure reconciliation require integration testing.

## Local preview

From the GuildFlow repository root:

```powershell
python -m http.server 4174 --bind 127.0.0.1 --directory docs/design/v2/prototypes
```

Open [the gallery](http://127.0.0.1:4174/). The server serves the prototype directory only. The project uses no external runtime assets or build step. Edit [workspace.js](prototypes/workspace.js) for screens and interactions, [studio.css](prototypes/studio.css) for tokens and responsive layouts, and [print.js](prototypes/print.js) for the original illustrations. Bundled fonts include their OFL licenses.

## Approval

The proposed direction is **Collaborative Studio**. Selection and approval of root DESIGN.md belong to the project owner. The [comparison](CONCEPT_COMPARISON.md) gives the tradeoffs. The [research evidence](RESEARCH_EVIDENCE.md), [reference matrix](REFERENCE_MATRIX.md), [pattern library](PATTERN_LIBRARY.md), [architecture](INFORMATION_ARCHITECTURE.md), [user flows](USER_FLOWS.md) and [visual QA](VISUAL_QA.md) accompany this review.
