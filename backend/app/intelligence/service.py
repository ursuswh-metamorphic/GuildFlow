"""One typed workflow. No independent runtime agents or automatic governance actions."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import Actor
from app.auth.models import LoginSession, User
from app.core.errors import APIError, conflict
from app.intelligence.context import ProjectContextAssembler
from app.intelligence.graph import candidate_graph, digest, impact_paths
from app.intelligence.models import AnalysisJob
from app.intelligence.policy import AgentPolicyBoundary, PolicyViolation
from app.intelligence.provider import PROMPT_VERSION, ProviderUnavailable, StructuredProvider
from app.intelligence.schemas import AnalysisOutput, GroundingOutput, HowOutput, WhenOutput
from app.intelligence.scope_review import hold_for_review, review_reason


def extraction_context(context: dict) -> dict:
    """Scope extraction does not need provenance blobs or repeated graph edges.

    Keep every signed clause, discussion, task, party and advisory proposal intact.
    Evidence semantic bytes were never available to the model. Full metadata and
    the stored graph remain in the immutable job for deterministic impact paths.
    """
    return {
        **context,
        "sources": [s for s in context["sources"] if s["kind"] != "EVIDENCE"],
        "edges": [],
        "projection": (
            "SCOPE_EXTRACTION; signed and coordination text intact; full graph retained server-side"
        ),
        "withheldEvidenceMetadata": [
            {"sourceId": s["id"], "provenance": s["trust"]}
            for s in context["sources"]
            if s["kind"] == "EVIDENCE"
        ],
        "evidenceMeaning": "Metadata does not establish requested scope, authorship or quality",
    }


def grounding_input(context: dict, analysis: AnalysisOutput) -> dict:
    """Independent entailment sees cited sources, not earlier scope conclusions."""
    cited = {c.sourceId for r in analysis.requirements for c in r.citations}
    focused = {
        **context,
        "sources": [s for s in context["sources"] if s["id"] in cited],
        "edges": [],
        "projection": "REQUIREMENT_CITED_SOURCES_ONLY; not a scope/acceptance decision",
    }
    return {
        "context": focused,
        "candidates": {
            "requirements": [
                {
                    "id": r.id,
                    "statement": r.statement,
                    "citations": [c.model_dump() for c in r.citations],
                }
                for r in analysis.requirements
            ]
        },
    }


def mediation_context(context: dict, result: dict) -> dict:
    """Keep signed/discussion/coordination facts; omit only uncited evidence metadata."""
    analysis = result["analysis"]
    cited = {c["sourceId"] for r in analysis["requirements"] for c in r["citations"]}
    cited.update(c["sourceId"] for c in analysis["scope"]["agreementCitations"])
    sources = [s for s in context["sources"] if s["kind"] != "EVIDENCE" or s["id"] in cited]
    kept = {s["id"] for s in sources}
    return {
        **context,
        "sources": sources,
        "edges": [],
        "graphProjection": (
            "Full graph and path witnesses retained in analysis; "
            "timing/composition receive impact IDs/levels"
        ),
        "projection": (
            "MEDIATION; full evidence metadata remains server-side, private bytes withheld"
        ),
        "omittedUncitedEvidenceIds": [s["id"] for s in context["sources"] if s["id"] not in kept],
    }


def mediation_analysis(result: dict) -> dict:
    # Source text/financial constraints remain in mediation_context. Prior model
    # explanations and relation prose add token cost but establish no authority.
    # Preserve complete analysis/grounding/path witnesses in the server result.
    scope = result["analysis"]["scope"]
    return {
        "analysis": {
            "requirements": [
                {key: r[key] for key in ["id", "statement", "citations", "uncertainties"]}
                for r in result["analysis"]["requirements"]
            ],
            "scope": {key: value for key, value in scope.items() if key != "explanation"},
        },
        "grounding": {
            "assessments": [
                {key: a[key] for key in ["requirementId", "status"]}
                for a in result["grounding"].get("assessments", [])
            ]
        },
        "impacts": [
            {
                "sourceId": p["sourceId"],
                "level": p["level"],
                # A single speculative hop taints the entire witness. A stored
                # path still starts from a model-selected seed.
                "linkBasis": (
                    "STORED_ONLY"
                    if p.get("path")
                    and all(e.get("provenance") == "STORED_PROJECT_LINK" for e in p["path"])
                    else "UNVERIFIED"
                ),
            }
            for p in result["impacts"]
        ],
        "estimates": result["estimates"],
        "acceptedObligations": [],
        "humanReviewRequired": True,
        "evidenceAlignment": result["evidenceAlignment"],
    }


def timing_input(context: dict, result: dict | None = None) -> dict:
    """Timing observes dialogue; composition separately receives signed constraints."""
    focused = {
        **context,
        "sources": [s for s in context["sources"] if s["kind"] in {"DISCUSSION", "PREFERENCE"}],
        "edges": [],
        "signedBaselineReferences": [s["id"] for s in context["sources"] if s["trust"] == "SIGNED"],
        "projection": "CONVERSATION_TIMING_ONLY; silence never accepts changed terms",
    }
    payload = {"context": focused}
    if result is not None:
        states = {a["requirementId"]: a["status"] for a in result["grounding"]["assessments"]}
        payload["groundedRequestSummary"] = [
            {"id": r["id"], "statement": r["statement"], "grounding": states[r["id"]]}
            for r in result["analysis"]["requirements"]
        ]
        payload["scopeLabelAdvisoryOnly"] = result["analysis"]["scope"]["label"]
    return payload


def run_analysis(context: dict, provider, authorize=None, cooldown=False, checkpoint=None) -> dict:
    def complete(task, data, schema):
        if authorize:
            authorize()
        return provider.complete(task, data, schema)

    boundary = AgentPolicyBoundary()
    analysis = complete("extract", {"context": extraction_context(context)}, AnalysisOutput)
    boundary.analysis(analysis, context)
    hold = review_reason(analysis, context)
    if hold:
        analysis = hold_for_review(analysis, hold)
    if checkpoint:
        checkpoint({"analysis": analysis.model_dump()})
    grounding = complete(
        "ground",
        grounding_input(context, analysis),
        GroundingOutput,
    )
    boundary.grounding(analysis, grounding)
    supported = {a.requirementId for a in grounding.assessments if a.status == "SUPPORTED"}
    if analysis.scope.label == "IN_SCOPE" and len(supported) != len(analysis.requirements):
        # The extraction checkpoint remains an immutable pre-grounding observation.
        hold = "Some requested actions lack independent support. Review each action separately."
        analysis = hold_for_review(analysis, hold)
    graph = candidate_graph(context, analysis, grounding)
    result = {
        "analysis": analysis.model_dump(),
        "grounding": grounding.model_dump(),
        "impacts": impact_paths(graph["nodes"], graph["edges"], analysis.scope.affectedSourceIds),
        "acceptedObligations": [],
        "humanReviewRequired": True,
        "estimates": context["estimates"],
        "evidenceAlignment": "NOT_ASSESSED_PRIVATE_BYTES_WITHHELD",
    }
    if checkpoint:
        checkpoint({"grounding": grounding.model_dump(), "impacts": result["impacts"]})
    focused_context = mediation_context(context, result)
    focused_analysis = mediation_analysis(result)
    when = (
        WhenOutput(
            decision="NO_INTERVENTION",
            sourceIds=[],
            explanation=hold or "Mediation cooldown; humans can continue the discussion.",
        )
        if cooldown or hold
        else complete("when", timing_input(context, result), WhenOutput)
    )
    source_ids = {s["id"] for s in context["sources"] if s["kind"] in {"DISCUSSION", "PREFERENCE"}}
    if not set(when.sourceIds) <= source_ids:
        raise PolicyViolation("UNKNOWN_MEDIATION_REFERENCE")
    if when.decision != "NO_INTERVENTION" and (not when.sourceIds or not supported):
        # Failure to ground a request is not a license to invent a mediation issue.
        when = WhenOutput(
            decision="NO_INTERVENTION",
            sourceIds=[],
            explanation="No grounded candidate; human clarification required.",
        )
    result["when"] = when.model_dump()
    if checkpoint:
        checkpoint({"when": when.model_dump()})
    result["mediation"] = None
    if when.decision != "NO_INTERVENTION":
        how = complete(
            "how",
            {
                "context": focused_context,
                "analysis": focused_analysis,
                "decision": when.model_dump(),
            },
            HowOutput,
        )
        boundary.mediation(how, context)
        if how.proposal:
            boundary.proposal(how.proposal, context)
        result["mediation"] = how.model_dump()
        if checkpoint:
            checkpoint({"mediation": how.model_dump()})
    return result


def assert_current(db, job, registry, identity):
    context, fingerprint = ProjectContextAssembler().assemble(
        db, job.project_id, identity, registry, job.issue_id, exclude_analysis_id=job.id
    )
    if fingerprint != job.context_hash:
        raise conflict("Analysis is stale; request analysis of the current project context.")
    return context


def process_one(engine, settings, registry, provider_factory=None):
    """Claim once with a lease; crashed jobs fail rather than silently spending again."""
    now = datetime.now(UTC)
    with Session(engine) as db, db.begin():
        expired = list(
            db.scalars(
                select(AnalysisJob)
                .where(
                    AnalysisJob.status == "RUNNING",
                    AnalysisJob.lease_until < now,
                )
                .with_for_update(skip_locked=True)
                .limit(10)
            )
        )
        for row in expired:
            row.status, row.error_code = "FAILED", "WORKER_LEASE_EXPIRED"
        job = db.scalar(
            select(AnalysisJob)
            .where(AnalysisJob.status == "QUEUED")
            .order_by(AnalysisJob.created_at, AnalysisJob.id)
            .with_for_update(skip_locked=True)
            .limit(1)
        )
        if job is None:
            return bool(expired)
        job.status, job.lease_until = "RUNNING", now + timedelta(minutes=9)
        job_id, context = job.id, job.context
        request_limit = job.trace.get("requestLimit", 4)
        recent = db.scalar(
            select(AnalysisJob)
            .where(
                AnalysisJob.project_id == job.project_id,
                AnalysisJob.issue_id == job.issue_id,
                AnalysisJob.status == "SUCCEEDED",
                AnalysisJob.created_at > now - timedelta(seconds=60),
            )
            .order_by(AnalysisJob.created_at.desc())
            .limit(1)
        )
        cooldown = bool(recent and recent.result and recent.result.get("mediation"))
    provider = (
        provider_factory()
        if provider_factory
        else StructuredProvider(settings, max_requests=request_limit)
    )
    result, error = None, None
    try:
        # Recheck authorization immediately before disclosing anything to a provider.
        def authorize():
            with Session(engine) as db, db.begin():
                job = db.get(AnalysisJob, job_id)
                if job.status != "RUNNING" or job.lease_until <= datetime.now(UTC):
                    raise APIError(409, "ANALYSIS_LEASE_EXPIRED", "Analysis lease expired.")
                if (
                    job.model != settings.ai_model
                    or job.prompt_version != PROMPT_VERSION
                    or job.trace.get("providerId") != digest({"endpoint": settings.ai_endpoint})
                ):
                    raise ProviderUnavailable("PROVIDER_CONFIGURATION_CHANGED")
                assert_current(db, job, registry, job_actor(db, job))

        if isinstance(provider, StructuredProvider):
            provider.before_request = authorize

        def checkpoint(values):
            authorize()
            with Session(engine) as db, db.begin():
                row = db.scalar(
                    select(AnalysisJob).where(AnalysisJob.id == job_id).with_for_update()
                )
                if row.status != "RUNNING":
                    raise PolicyViolation("ANALYSIS_NOT_RUNNING")
                row.stage_results = {**(row.stage_results or {}), **values}

        result = run_analysis(context, provider, authorize, cooldown, checkpoint)
    except PolicyViolation as exc:
        error = str(exc)
    except ProviderUnavailable as exc:
        error = str(exc)
    except APIError:
        error = "CONTEXT_STALE_OR_UNAUTHORIZED"
    except Exception:
        error = "ANALYSIS_FAILED"
    with Session(engine) as db, db.begin():
        job = db.scalar(select(AnalysisJob).where(AnalysisJob.id == job_id).with_for_update())
        if job.status != "RUNNING":
            return True
        if error is None:
            try:
                assert_current(db, job, registry, job_actor(db, job))
            except Exception:
                error = "CONTEXT_CHANGED_DURING_ANALYSIS"
        job.trace = {**job.trace, **provider.trace}
        job.status = (
            "SUCCEEDED"
            if error is None
            else "STALE"
            if error
            in {
                "CONTEXT_CHANGED_DURING_ANALYSIS",
                "CONTEXT_STALE_OR_UNAUTHORIZED",
            }
            else "FAILED"
        )
        job.error_code, job.result = error, result if error is None else None
        if error is None:
            job.graph = candidate_graph(
                job.context,
                AnalysisOutput.model_validate(result["analysis"]),
                GroundingOutput.model_validate(result["grounding"]),
            )
    return True


def job_actor(db, job):
    session = db.get(LoginSession, job.session_id)
    if not session or session.revoked_at or session.expires_at <= datetime.now(UTC):
        raise APIError(403, "AUTHORIZATION_EXPIRED", "Analysis authorization expired.")
    return Actor(db.get(User, job.created_by), session, "")
