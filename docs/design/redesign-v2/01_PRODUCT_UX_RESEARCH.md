# Product research · GuildFlow V2

18 December 2026 · Desk research and expert walkthrough. The three personas below are working hypotheses for the testnet MVP. No one was recruited or interviewed. The [product brief](../../01_PRODUCT_SPEC.md), [scope](../../02_MVP_REQUIREMENTS.md), [workflow audit](02_BASELINE_AUDIT.md) and [reference board](03_COMPETITIVE_RESEARCH.md) informed the review.

## The decision to design for

A team can finish a task while the corresponding delivery still awaits client review. A source check may succeed while the evidence inclusion proof remains untested. An accepted share may still await settlement. A single completion indicator would conflate these facts. Pair each consequential action with the specific obligation, person, version and amount it affects.

| Working persona and situation | What they need on arrival | Main source of cognitive load | What a successful walkthrough should demonstrate |
|---|---|---|---|
| Client reviewing two recipients on a phone | Which share needs review, evidence, funded version and time limit | Separating current agreement from funded terms and distinguishing unpaid from disputed | Identifies the submitted share, traces PR 42 to M1 and explains why missing review data blocks action |
| Contributor returning from a developer tool | Assigned task, acceptance criterion, due date, evidence state and own allocation | Mapping source identity to a project, spotting an unanchored record and keeping coordination separate from payment | Can identify the next assignment, correct the evidence link without rewriting history and trace the claim to its fixed recipient |
| Named resolver entering an unfamiliar case | Disputed recipient, amount, governing version, deadline, both statements and fallback | Unfamiliar facts, missing narratives and pressure to infer a cause | Names the missing information, locates each account and describes the effect on the disputed share alone |

A project lead is a contributor with coordination duties. Starting a project, managing scope and inviting participants confer no treasury override. A guild member's project access must be established independently. A person may need different guidance after switching projects.

## What should remain visible

1. **Before opening a record**, show project, role, test status, active version, next decision, applicable deadline and data availability. A failed read needs a retry and explanation.
2. **At the decision**, show signed criteria, exact amounts and units, funded version, recipient, provenance, limits on authority and consequences. Show uncertainty or a missing statement at the point where a person might rely on it.
3. **On request**, expose canonical data, transaction identifiers, inclusion paths, model version and source excerpts. Keep full wallet and signing facts in the final review even if a prior list uses a concise summary.

## Comprehension test key

Use the synthetic Northstar scenario. These are expected answers for a future moderated session, separate from automated navigation and agent evaluation.

| Prompt | Expected answer or safe limitation |
|---|---|
| What should the client do next? | Inspect the submitted delivery and supporting evidence against the funded terms before considering acceptance. |
| What governs the work? | v2 is active and M1 was funded under v2 here. The proposed scope change has no effect yet. A later version can differ from the funding version. |
| What was verified? | PR 42 has a verified source. This leaves quality, authorship and batch inclusion to their respective checks. |
| Was this delivery accepted? | Acceptance is pending on the PR record. The submitted share has no confirmed acceptance in this snapshot. |
| How are funds allocated? | The 3.000000 tUSD8 fixture contains 1.200000 paid, 1.500000 submitted and 0.300000 disputed. No refund is shown. |
| What is unpaid? | 1.800000 including 0.300000 disputed. Adding the dispute again overstates the balance. |
| Why is there a dispute? | The concept case includes a reported missing export column. The baseline resolver fixture lacks the statement. The correct baseline answer is unknown. |
| Who authorizes a change? | Fixed parties sign the complete agreement. The client reviews acceptance. The named resolver acts within the signed window. Votes, model output and silence cannot sign for anyone. |

Record first answer, section visited, mistaken action, recovery and whether assistance was needed. Treat a wrong recipient, double count, inferred consent or mistaken proof of quality as a critical misunderstanding. No satisfaction or completion estimate follows from this answer key.

Financial and evidence constraints come from [governance](../../05_AGREEMENT_GOVERNANCE.md), [evidence](../../06_EVIDENCE_PROTOCOL.md), [contracts](../../07_SMART_CONTRACT_SPEC.md) and [security](../../10_SECURITY_SPEC.md).
