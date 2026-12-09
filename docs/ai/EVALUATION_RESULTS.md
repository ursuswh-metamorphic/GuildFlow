# Evaluation status — 9 December 2026

No actual LLM run or model-quality score is claimed. Provider/model/credential location and a small spending limit have been requested from the owner; no configured provider has been used. Production defaults to disabled. Fixture outputs are injected only by tests and cannot be selected through production environment configuration.

[Evaluation cases](evaluation-cases.json) contain 18 synthetic, **agent-drafted** cases. They require human review and correction before they can serve as benchmark ground truth. They cover extraction, hallucination, contradictions/duplicates, scope, graph impacts, evidence separation, productive silence/deadlock, conflicting preferences/false consensus, stale versions and injection/authorization failures. They are not described as human-reviewed.

| Measurement | Actual status |
|---|---|
| Extraction precision / recall / F1 | Unmeasured; needs real outputs and human atomic-requirement alignment |
| Unsupported candidate acceptance / legitimate rejection | Unmeasured model quality; deterministic source and no-auto-acceptance guards tested separately |
| Scope accuracy / macro-F1 | Unmeasured |
| Affected obligation / party F1 | Unmeasured model seed quality; deterministic graph paths tested |
| Evidence alignment accuracy | Unmeasured; raw private evidence deliberately withheld in MVP |
| Intervention precision / unnecessary intervention rate | Unmeasured; fixture productive-silence and explicit when/how branching tested |
| Consensus accuracy | Explicit-decision fixture checks only; no human satisfaction claim |
| Proposal constraint violations / unauthorized execution | Guard tests only; no model attack-success-rate claim |
| Actual LLM latency / token usage / monetary cost | Unmeasured; no API spend made by this implementation |
| B0 direct context / B1 grounded graph / B2 mediator | Comparison pending same-model real runs and reviewed labels |

The executable offline research smoke ran only inspected upstream metric function bodies. ReqLens fixtures: missing fake decision gives UAR=1, HRR=0; one unresolved of two seeded defects gives DLR=0.5. ProMediate success threshold fixtures passed; its no-mediator frequency fixture produces -0.5, an upstream assumption unsuitable for GuildFlow. These values test metric behavior, not the intelligence layer's performance.

Local implementation validation is recorded in [phase4-python.txt](../testing/phase4-python.txt): the first expanded run passed 20 tests in 26.23 seconds. Actual PostgreSQL migrations and API checks use isolated random schemas; provider responses and chain snapshots in this suite are explicitly fixture doubles. Full historical financial, Anvil, Node, production-build and browser regressions are reported separately when completed.

Before reporting B0/B1/B2 metrics: pin model/provider and prompt version, use the same authorized input snapshots, record bounded request counts/usage/latency, distinguish direct model candidates from gated supported candidates and actual signed obligations, align outputs to reviewed atomic labels, count failed/missing outputs conservatively, and report abstentions and legitimate rejection alongside unsupported acceptance. Do not use the trivially empty `acceptedObligations` list as a model-quality metric.
