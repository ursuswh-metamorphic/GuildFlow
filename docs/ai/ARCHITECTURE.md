# Advisory intelligence architecture

Phase 4 extends the modular monolith. The workflow is request → authorized context → typed extraction → independent grounding → deterministic source gate → graph impacts → decide when → optionally decide how → human preferences/review → existing proposals/votes/signatures. It never signs or broadcasts.

| Module | Responsibility |
|---|---|
| `backend/app/intelligence/context.py` | Existing `project_access` first; confirmed active manifest matching; task/party/proposal/vote metadata and issue discussion; evidence hashes/provenance only. No decryption, OAuth secrets or signatures. |
| `graph.py` | Minimal TOEG as PostgreSQL JSONB snapshots, existing entity IDs, source/version/effective/observed time, typed provenance; deterministic BFS witnesses; model relations explicitly remain candidates. |
| `schemas.py`, `policy.py` | Strict extra-forbidden structures; exact Unicode span checks; source/reference allowlists; signed citations for non-insufficient scope labels; exact-once grounding coverage; no automatic accepted obligations. |
| `provider.py` | Administrator-configured OpenAI-compatible structured JSON endpoint/model; no provider SDK dependency; TLS or explicit loopback; no redirects/tools; bounded bodies, time, output/input text and calls. |
| `service.py`, existing `worker.py` | Durable job lease, context/ACL/session checks before disclosure and after generation; no automatic retries or silent fixture fallback. Separate when/how; productive silence and cooldown. |
| `router.py` | Authenticated discussion sequence, issue-level decisions and explicit proposal review. `SUBMIT` invokes the existing proposal route with its complete role, canonical version and funded-state validation. |
| `claims.py` | Read-only deterministic recommendations from a canonical confirmed settlement snapshot. Fixed award/refund bounds, challenge deadline, terminal-state exclusions; no calldata or intent creation. |
| `apps/web/components/intelligence-workspace.tsx` | Integrated Modern Guild discussion, grounded requirements, impacts, neutral options, explicit participant decisions and reviewed scope wizard. |

## Data and temporal behavior

Additive migration `0009` creates issues, append-only authenticated discussion events, analysis jobs with immutable context/hash and terminal results, per-analysis/option/participant current preferences, and append-only proposal reviews. Existing agreements, signatures, evidence, chain checkpoints, intents and broadcast history are untouched.

Context hashes are project/issue scoped, versioned and deterministic. Source timestamps come from persisted records; signed effective time is the confirmed chain block reference. A discussion has its own agreement version. Task revisions and coordination status participate in the hash. Global discussion sequence, active manifest, project parties, proposal/vote state and funded milestone IDs invalidate stale results. Confirmation height is not treated as a new business version on every block.

Temporal limitations are explicit: source creation time is the persisted initial observation, while the analysis job creation time identifies the assembled snapshot. The existing task schema does not supply a historical effective timestamp for each mutable coordination-state change. Revision/status changes invalidate context, but this MVP does not invent their effective times or reconstruct a complete historical task-state timeline.

Model-derived links never become signed facts. Grounding is an additional model judgement after deterministic source validation, not a proof of entailment. Neither supported requirements nor explicit option approval bypass existing signatures. Unknown budget, workload and schedule estimates remain null. Source authentication and evidence integrity do not establish semantic relevance, functional quality or client acceptance; private bytes are withheld in this MVP and semantic evidence scoring remains deferred.

Discussion supports 100 events and 30 issues per project; task/proposal/evidence context reads are bounded to 100 records per class and reject overflow instead of silently truncating. This bounded MVP needs pagination/snapshot selection before supporting larger projects.

## Provider configuration and budget

AI is disabled by default. Set `GUILDFLOW_AI_ENABLED=true`, `GUILDFLOW_AI_ENDPOINT` (base URL ending in e.g. `/v1`), `GUILDFLOW_AI_MODEL`, and optional `GUILDFLOW_AI_API_KEY` only in private local configuration. A provider must support Chat Completions JSON-schema structured outputs and `max_completion_tokens`. Not every provider/model is compatible; failed schemas/HTTP calls return a redacted failed job, not a fabricated analysis.

Defaults: at most 4 requests per analysis, 4 analysis jobs per user per 24 hours, 4,000 output tokens per request, 24,000 conservative input text-token units (UTF-8 bytes plus system prompt/schema), 45-second HTTP timeout, 50-second streaming deadline, 256 KB response limit, nine-minute job lease, 60-second intervention cooldown. The byte bound deliberately overestimates text tokens; it is not a reported tokenizer measurement. Sources are supplied as exact preindexed spans rather than asking the model to calculate character offsets. No automatic retry spends additional credits; a new explicit request is needed after failure. A process crash expires to failure, not duplicate provider execution. Limits are bounded configuration, not a monetary billing guarantee. Optional request pacing/reasoning effort support Groq; the dedicated [Groq setup](GROQ_SETUP.md) uses a 65-second interval, low effort and 2,000 completion tokens.

Idempotency keys bind the authenticated request; duplicate successful/running identical snapshots are reused within that project/issue and the same model/prompt/provider identity. Provider changes invalidate queued disclosure. There is no shared cross-tenant context cache. Traces store request count, model/prompt version, reported token counts, usage-completeness flag, HTTP latency and pacing time, without raw HTTP errors, headers or credentials. Usage is recorded even if output schema validation fails; missing usage is unknown, not zero cost. Raw outputs live only in project-protected analysis records; do not publish private discussion/model outputs as test artifacts.

Existing Merkle inclusion records are checked locally using the existing canonical-record/proof verifier, even after GitHub grant revocation. Their stored anchor status/transaction are explicitly historical observations; current canonical anchor verification remains the existing evidence proof API's responsibility. No private snapshot is decrypted or sent to the model. Model-suggested links never change an evidence record or its provenance.

## Security scope

CaMeL-inspired control/data separation follows the owner's notes. The model has no SQL, arbitrary HTTP, shell, browser, OAuth, wallet or signing tool. Its only output is typed data. Exact citations constrain references but cannot eliminate semantically misleading claims or malicious prose; humans must review. No Settlement Mandate or bounded executor exists, so autonomous execution always fails closed. Canonical claim recommendations must be rechecked by existing human transaction preparation before any wallet action.

The intentionally revoked GitHub project grant stays revoked. Reading already-authorized stored evidence metadata does not reconnect the App or collect new PRs. No new contracts, public transactions, public repository publication or hackathon submission are part of this slice.
