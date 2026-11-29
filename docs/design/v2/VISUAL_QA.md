# Browser and visual QA · 29 November 2026

**Final result.** Local Chrome with Playwright rendered all three directions at 1440 × 900, 768 × 1024 and 390 × 844. There are **96 final viewport screenshots**: 81 default screens (eight product screens and one moodboard per direction at each size), nine mobile state screenshots, three desktop evidence detail dialogs and three desktop payment confirmations. The screenshot directory preserves actual viewport dimensions. Longer records scroll.

## Screenshot review and refinements

| Pass | What the screenshot showed | Change and verification |
|---|---|---|
| 1 · hierarchy and artwork | The first Studio mobile cover consumed most of the first viewport and exposed only the start of the queue. The wide Ledger print cropped the outer rosette. Its display type also made exact financial figures harder to scan. | Set Studio copy and art side by side on mobile, moved the date and role into a compact heading, contained the engraving in its plate and switched Ledger/Guild money to tabular DM Sans. [Studio before](qa/refinements/studio-mobile-before.jpg) · [Ledger before](qa/refinements/ledger-desktop-before.jpg) · [Ledger after](qa/screens/ledger-workspace-1440.jpg) |
| 2 · mobile controls and trust | Shorter cover exposed all three priorities, but long option names pushed the role control beyond the 390px viewport. Automated geometry reported 74px overflow in each direction. On client and resolver screens the fixed amount followed the entire record on mobile. | Gave the selector a shrinkable grid track and short role labels, retained identity in the record, restored provenance labels in phone lists and introduced a compact recipient/amount summary before the evidence. Separated the public landing masthead from signed-in navigation. [Intermediate overflow](qa/refinements/studio-mobile-selector.jpg) · [Corrected workspace](qa/screens/studio-workspace-390.jpg) · [Mobile client review](qa/screens/studio-client-390.jpg) |
| Final · interaction and responsive review | Desktop overview, evidence and confirmation read distinctly across directions. Tablet permits side-by-side financial review. On mobile the diff stacks and the exact share is readable before long statements. | Checked all 81 default combinations for horizontal overflow. Tested all 27 combinations of state, direction and viewport on escrow. Repeated the simulated acceptance, fixed payout and bounded resolution in all directions. |

## Checks and commands

Use the repository's Playwright dependency or point `GUILDFLOW_PLAYWRIGHT` to an installed Playwright package. The check starts and closes its own ephemeral loopback server. This run used Playwright bundled with the installed Playwright CLI and local Chrome.

```powershell
$env:GUILDFLOW_PLAYWRIGHT = Join-Path $env:APPDATA 'npm/node_modules/@playwright/cli/node_modules/playwright'
node docs/design/v2/qa/check.cjs final
```

Final output: **96** captures, **27** state recoveries, **0** page exceptions or unexpected external requests, **0** overflowing default layouts. **189** rendered foreground/background samples from kickers, primary actions, status text, cover descriptions, amount units and selected navigation had a minimum contrast ratio of **5.05:1**. Chrome used reduced-motion mode in the automated run.

The check covers the setup walkthrough, role-specific queues and restricted resolver navigation, project tabs, version comparison, voting, evidence filtering, Enter to open a record, Escape and focus return, a separate acceptance and claim, invalid resolver award rejection, both settlement recipients and reset. The tested split leaves **4,200.000000 paid + 600.000000 refunded = 4,800.000000 funded**, all simulated. State views remove financial actions while data is unavailable.

`playwright-cli -s=guildflow-v2-review open http://127.0.0.1:4174/ --browser=chrome` opened the served gallery. An initial favicon request returned 404. An explicit empty favicon removed the request. The final CLI console check returned **0 errors and 0 warnings**. A test initially matched rendered uppercase Modern Guild headings case-sensitively. The corrected assertions check the same text case-insensitively.

| Desktop | Tablet | Mobile |
|---|---|---|
| [Studio evidence detail](qa/screens/studio-evidence-detail-1440.jpg) | [Studio project](qa/screens/studio-project-768.jpg) | [Studio read error](qa/screens/studio-error-390.jpg) |
| [Ledger agreement](qa/screens/ledger-agreement-1440.jpg) | [Ledger escrow](qa/screens/ledger-escrow-768.jpg) | [Ledger empty state](qa/screens/ledger-empty-390.jpg) |
| [Guild payment confirmation](qa/screens/assembly-payment-confirmation-1440.jpg) | [Guild resolution](qa/screens/assembly-dispute-768.jpg) | [Guild loading](qa/screens/assembly-loading-390.jpg) |

[All final screenshots](qa/screens) · [Runnable checks](qa/check.cjs)

**Limits.** Chromium viewport emulation covers layout and the exercised keyboard path. Physical touch devices, VoiceOver/TalkBack, browser zoom and other engines still need evaluation. Sampled contrast is narrower than an accessibility conformance audit. The simulations use discrete time advancement and whole-token resolver input for comparison. Backend, contract and chain suites were outside the affected paths.
