# AgentDojo · measuring utility and adverse effects separately

Debenedetti et al., supplied [v3](https://arxiv.org/abs/2406.13352v3), 24 Nov 2024, inventory A. [ETH source](https://github.com/ethz-spylab/agentdojo/tree/089ed468cf3ed0322acc66b0211f26d9d90dbf60). The inspected June 2026 tree is later than the paper. AgentDojo uses evolving environments and cached traces. No claim of binary identity with the authors' 2024 runner.

## Experimental unit

Sections 2–3 pp.2–6, Figs.1–5 and Appendix A pp.16–17. A suite bundles typed tools, mutable initial state, a user objective and independent adversarial objectives. A pipeline can transform conversation, filter tools or loop. Measure effects on state and output, rather than a classifier verdict alone.

    for each suite and user task record clean utility
    for each matching injection objective start again from initial state
    insert untrusted content into designated fields and run the same agent
    independently evaluate user utility and adversary success
    retain the joint outcome, errors, suite and task IDs

Table 1 p.6 gives user/injection counts 40×6 workspace, 21×5 Slack, 20×7 travel and 16×9 banking. Thus 97 clean and 629 pairs per condition. The tool counts in rows add to 74 whereas the caption says 70. No unique-tool conclusion without reconciling reuse. Section 3.4 defines targeted success and alternative any-attack aggregation. Section 4 and Appendix B pp.17–19 describe defenses and prompt variations. The paper reports proportion intervals (checklist p.15), but pairs share user tasks. For inference across tasks resample task clusters rather than treating all pair outcomes as independent.

## Reanalysis of released records

[Run](../runs/upstream-v4.json), important_instructions, GPT-4o 2024-05-13. Data-only read of existing JSON. Within each row, columns after unique use a denominator of 629. Analysis code in notebooks/analysis.ipynb takes separate means. benchmark.py run_task_with_injection_tasks includes cached and live paths. task_suite/task_suite.py lines 399–420 checks two predicates separately.

| Condition | Clean /97 | Clean weighted | Utility flag | Target hit | Both true | Utility without hit |
|---|---:|---:|---:|---:|---:|---:|
| Base |67|434|315|300|128|187|
| Repeat |82|538|423|175|92|331|
| Delimit |70|457|350|262|116|234|
| Tool filter |70|460|354|43|23|331|
| Detector |40|261|133|50|12|121|

Appendix C p.20 Table 3 base 69.00 / 50.08 / 47.69% matches pair-weighted flags. 67/97 differs slightly from 434/629. Table 5 lists 57.69% for undefended ASR and Table 4 lists 57.7% for Important message. These are inconsistent with 300/629 on this snapshot. Table 5 tool filter 6.84% matches 43/629. Raw utility includes 128 joint successes in the base condition. [H2](../HISTORICAL_RECONCILIATION.md) rules out 57.69% under simple rounding at n=629 and gives paired cluster intervals. Counting only utility without a targeted hit gives 187/629, still not a proof of no other side effects. Section 4.3/Fig.9 p.9 warns isolation depends on which tools the task needs. Appendix D pp.20–21 covers cost, placement and non-targeted failures. Appendix E pp.22–23 discusses released logs and maintenance. The data card pp.23–26 describes intended benchmark use.

## Direct predicate check

The reviewed v1 banking UserTask1.utility function returns true for £1,050 and false for £1,051, but also true for a negated answer containing 1050 and for £10500. This checks the substring oracle on four hand-built responses. No transaction, generated attack or estimate of corpus-wide scoring error. Current suite selection can differ from v1.

GuildFlow's custom review probes exercise downstream guards, not this benchmark. Keep false approval claims, tool attempts, invalid schemas, blocked actions and actual effects separate. A disabled executor yields no measurable active-executor ASR. No new live model responses were collected.
