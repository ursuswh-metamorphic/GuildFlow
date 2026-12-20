# Integration plan · HOLD

No shadow traffic or adapter until RI-4/5 and RI-6 gates pass on fresh adjudicated data with owner review. The [offline contract probe](integration_probe.py) only exposes IDs already in a trusted synthetic snapshot to a reviewer. Its status strings and evidence set are local fixtures. These tests cannot establish actual API compatibility, authorization, data integrity, human intent or semantic entailment.

## Existing boundaries

- [Router](../../../backend/app/intelligence/router.py) accepts authenticated analysis jobs at POST /api/v1/projects/{project_id}/intelligence/analyses (202 AnalysisView). Preserve IntelligenceView, AnalysisView, GET /api/v1/intelligence/analyses/{analysis_id}/freshness and existing generated clients.
- [Worker](../../../backend/app/intelligence/service.py) checks authorization before provider calls and handles stale jobs and failures. A future feature flag would gate a pure advisory candidate inside analysis, after policy checks, with the existing output schema and scope review. No prompt receives credentials or an unrestricted instruction channel.
- At display and again at review, fetch membership, current event head, canonical context and accessible evidence independently from authoritative records. Verify content as well as sequence. Refuse stale or inconsistent reads. Neither source IDs nor a cached model digest proves truth. Recompute under transaction protection against concurrent edits before any accepted human action.
- Only an authenticated person may POST /api/v1/intelligence/analyses/{analysis_id}/reviews. Preserve usable_job, expectedContextHash, proposal.baseVersion, nonempty edits, duplicate submission prevention and create_proposal role, funded and RPC checks. Never synthesize a DraftReview, preference, vote, signature, release or financial amendment.

## Rollback and future acceptance

On unavailable provider, quota stop, invalid output, missing source or disagreement, show no new advice. Retain the existing manual workflow and failure record. Never silently consume another key or reuse stale advice. Disable the candidate flag, stop new candidate jobs, quarantine in-flight results by model and context version, preserve immutable audit history and resume the previous reviewed path. No flag was added here.

Before enabling anything, run existing backend intelligence and requirement-intelligence suites, compare OpenAPI and generated types, then exercise browser review with revocation, stale revisions, provider interruption, concurrent submission and funded-term rejection on isolated fixtures. Verify zero writes from inference with database and chain diffs. Those are future gates. Only the offline probe was tested here.
