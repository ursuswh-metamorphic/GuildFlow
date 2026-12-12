# Contribution intelligence

This extends the existing ReqLens-inspired typed source grounding and metadata assessment. It does not replace that architecture or alter settlement authority. Five separate observations remain: collection authentication, immutable-byte integrity, semantic relevance, functional witness, and human acceptance. Missing evidence is not failed work.

## Research adaptation

ReqLens's inspected `evidence_agent.assess`, `traceability_agent.build_trace_links` and separate human-review service motivate exact source/span references and evidence-closure validation. Existing [source inventory and mapping](UPSTREAM_RESEARCH_ANALYSIS.md) remains authoritative. No upstream framework/dependency is imported.

Re-inspected local PAIChecker checkout at `0f0a2aee87a3cfb40c92120c47225c4d83cb3dd7`: `src/run/paichecker.py::main` supplies issue description, PR description/comments, patch and test patch; `src/agents/multi_agent.py::_run_tier1` separates issue/scope/connection analysis, `_run_tier2` delegates code validation. GuildFlow adapts the distinction between a submitted patch, semantic scope support and functional checks. It rejects automatic multi-agent shell validation/retries: `src/environments/local.py::execute` uses `shell=True` with the host environment, and `get_template_vars` includes environment variables. That runner was not installed/executed. Our witness adapter never executes contributor code, has no shell/model tools and gives no trusted-runner attestation to user reports. This preserves the owner's private host and credentials; it limits conclusions when trusted CI evidence is absent.

## Selected-content workflow

The existing authenticated assessment preview/queue/history/cancel APIs accept `selectedSpans` and `witnessIds`. Each span pins evidence ID, exact immutable content hash, source revision and Unicode code-point start/end. At most eight spans, 8000 selected characters and 256KiB UTF-8 source snapshots are allowed. Cross-project, wrong hash/revision, out-of-bounds, duplicate or unverified selections fail closed. Exact selected excerpts replace amplified metadata in outgoing context. The preview names endpoint, model, signed criterion/version, hashes and selected source IDs/text. It makes no network call.

Heuristic sensitive-data detection blocks common tokens, secret/password assignments and private-key/seed labels. It is an additional guard, **not a complete secret detector**. The human must review every exact disclosed span. Selection changes require a new fingerprint and `shareSelectedContent=true` in addition to the existing reviewed-metadata consent. The fingerprint includes current context, endpoint/model/prompt and exact payload. Queue/worker checks session/access, active version and fingerprint before, after pacing and after inference. Cancellation before disclosure is immutable; an in-flight disclosure cannot be recalled. Retained GitHub bytes can be reviewed under current project access; this does not reconnect or reauthorize a revoked source grant.

No raw snapshot is copied into the queued selection. Terminal findings are immutable and may retain only cited excerpts from the expressly selected disclosure. Findings preserve exact criterion/version, evidence closure, source spans, contradictions, missing evidence, uncertainty and human-review recommendation. They cannot accept work, create financial rights, resolve disputes or sign.

## Functional witnesses

`POST/GET /projects/{id}/intelligence/witnesses` stores append-only reports pinned to current project/criterion/version, evidence hash/revision and the exact snapshot artifact hash. Reports include environment ID, bounded test IDs, PASS/FAIL/INCOMPLETE, coherent exit code and timezone-aware start/end, and summary. They are always `USER_REPORTED_NOT_ATTESTED`; a forged PASS is never silently promoted to a verified run. No local dynamic execution platform is introduced. The artifact is the referenced snapshot, not a claim that an external compiled artifact was verified.

`POST .../witness-reviews` appends authenticated CORROBORATES/CHALLENGES/INSUFFICIENT observations without modifying the report. These observations are distinct from contract acceptance and have no financial effect. Hash/revision/test mapping checks establish reference coherence, not truth of claimed execution. Future trusted CI attestation requires authenticated provider readback of the exact revision and is explicitly unimplemented; the current revoked GitHub grant is unchanged.

## Verification and consent status

`python -m pytest tests/test_contribution_content.py tests/test_alignment_workflow.py tests/test_evidence_alignment.py -q --tb=short`: **29 passed**, one existing warning, 48.71s, using a new PostgreSQL instance on loopback15433 and fresh per-test schemas. The first attempt had one strict timestamp adapter failure (28 passed); corrected JSON timestamp/UUID adapters passed. An earlier attempt targeting retained15432 was rejected by automatic review before execution; tests moved to separate synthetic storage, not a bypass.

All new content tests used in-process model doubles and synthetic snapshots: **zero live provider requests**, no private-content disclosure, no GitHub reconnect, financial changes or chain transactions. The previous one-call metadata permission remains consumed. Rich private-source live acceptance requires separate exact owner consent. UI and broad regression results are recorded separately when executed.
