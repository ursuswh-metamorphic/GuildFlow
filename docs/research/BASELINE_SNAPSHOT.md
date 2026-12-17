# B2 · 17 December 2026, before research changes

Local HEAD and origin/foundation/phase-0 both 066228ff1e35064b21cf3e8e97be032f7d1d46e6 (git ls-remote --heads origin, only remote branch returned). Local main f1108c7. Clean index and working tree. Offline Windows backend Python 3.12.2, frozen venv, pytest -q --disable-warnings with GUILDFLOW_TEST_DATABASE_URL, GUILDFLOW_RUN_CHAIN_E2E and GUILDFLOW_EXECUTOR_RPC_URL unset produced 286 passed, 157 skipped, 1 warning in 20.04s. The sandbox could not start the venv base interpreter. The host run succeeded. Integration skips are outside this offline denominator.

## Decision surface

Paths below are relative to backend/app/intelligence. context.py ProjectContextAssembler compares chain/DB, assembles signed scope, criteria, milestones, stored coordination, evidence metadata, discussions and preferences. Source.version generally inherits the active version, with overrides for events and preferences. Effective block and observation fields do not constitute historical replay.

service.py run_analysis uses provider.py guildflow-intelligence-16, configured Groq openai/gpt-oss-120b in the last authorized pilots. No model selected for new offline tests. The schema in schemas.py has up to 40 candidates but one collective ScopeFinding. extraction_context withholds evidence bodies and edges. grounding_input passes only cited sources and candidates. policy.py checks exact spans, signed references and grounding coverage. graph.py appends model relations and candidates of every grounding state before impact_paths BFS. Timing sees dialogue and signed IDs. A cooldown avoids when, zero supported candidates suppress how. Otherwise how is conditional. Proposal changes stay constrained. explicit_consensus uses participant records, never model agreement.

assessment.py preview and process_one revalidate selected content and permissions, alignment.py checks IDs, version, criterion and citation integrity, contribution.py verifies issuer attestations. None proves program behavior. No project, wallet, provider credential, revoked grant or historical database is required here. Owner actions ledger records prior 2/2 consumed, old executor retired. No new authority.

## Previous evidence retained

[Benchmark](../ai/BENCHMARK_V2.md), [failure analysis](../ai/RELIABILITY_ROOT_CAUSE.md), [existing runs](../ai/runs/). 18 drafted cases then v2 80, v3 100 (48 development, 36 validation, 16 candidate held out). No independent blind labels. Ten-case R1 closed inventory F1 0.7273, scope macro F1 0.2381 with two failures. Twelve configurations on one productive case each. Two-call deadlock M2 failed adapter option validation. Historical results remain unchanged. The earlier four-stage project success had a compound mobile/calendar candidate.

backend/scripts/remaining_evaluation.py input_for/infer/enforce and provider TASKS.benchmark differ from run_analysis. R1 selects from a pool, R2 seeds sources[0], M2 uses benchmark timing/composition, C variants change evidence. None isolates graph prediction or estimates free generation. Existing product and legacy evaluation scripts remain historical controls. No inference about model capability follows from a single model and unequal inputs.
