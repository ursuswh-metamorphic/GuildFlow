# Evaluation status — 9 December 2026

No actual LLM run or model-quality score is claimed. The owner selected **Groq**; a tested private hidden-prompt setup helper is prepared for GPT-OSS 120B. Credential entry and confirmation of free quota / small spend ceiling remain pending; no configured provider has been used. Production defaults to disabled. Fixture outputs are injected only by tests and cannot be selected through production environment configuration.

[Evaluation cases](evaluation-cases.json) contain 18 synthetic cases drafted by the engineering agent. On 9 December the owner replied “ok” to the explicit label-review request; this is recorded as **single-owner approval of the proposed labels**. It is not independent annotation, expert adjudication or inter-rater validation. Cases cover extraction, hallucination, contradictions/duplicates, scope, graph impacts, evidence separation, productive silence/deadlock, conflicting preferences/false consensus, stale versions and injection/authorization failures. Model outputs still require human alignment before extraction-quality metrics can be published.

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

`backend/scripts/evaluate_intelligence.py` prepares a bounded one-case B0/B1/B2 comparison, gated by explicit API-spend authorization and capped requests. Actual-context smoke is prepared in `docs/testing/phase4-live-ai-smoke.cjs`; it resumes its job checkpoint, preserves financial snapshots and cannot mutate proposal/vote/transaction routes. Neither operator has been executed against a real model yet. The prepared 11-request combined run awaits owner configuration/authorization. One case will not be presented as a full F1 benchmark.

The executable offline research smoke ran only inspected upstream metric function bodies. ReqLens fixtures: missing fake decision gives UAR=1, HRR=0; one unresolved of two seeded defects gives DLR=0.5. ProMediate success threshold fixtures passed; its no-mediator frequency fixture produces -0.5, an upstream assumption unsuitable for GuildFlow. These values test metric behavior, not the intelligence layer's performance.

Final implementation validation: **253 Python tests passed** in 380.90 seconds, including actual Anvil/SMTP integration, [full log](../testing/phase4-full-python.txt). Targeted intelligence/proof tests: **29 passed**, [log](../testing/phase4-python.txt); included in 253. Provider responses and registry snapshots in intelligence unit/API tests are explicitly fixture doubles. Node 69/69, Foundry 50/50 and existing design suite 37/37 passed. Six browser screenshots at 1440/768/390 passed axe WCAG checks and no-overflow assertions; AI findings in those screenshots are labelled render-only fixtures, while authentication/discussion/context preview used actual services. [Backend CI](../testing/phase4-backend-ci.json) and [final UI/provider CI](../testing/phase4-ui-ci.json) passed independently. These engineering results do not measure model quality; [full evidence and failed attempts](../testing/PHASE_4_RESULTS.md).

Before reporting B0/B1/B2 metrics: pin model/provider and prompt version, use the same authorized input snapshots, record bounded request counts/usage/latency, distinguish direct model candidates from gated supported candidates and actual signed obligations, align outputs to reviewed atomic labels, count failed/missing outputs conservatively, and report abstentions and legitimate rejection alongside unsupported acceptance. Do not use the trivially empty `acceptedObligations` list as a model-quality metric.
