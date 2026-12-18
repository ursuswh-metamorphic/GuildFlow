from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.dependencies import Actor, actor, mutation
from app.auth.models import User
from app.core.db import database
from app.core.errors import APIError, conflict, missing
from app.evidence.models import Evidence
from app.intelligence.alignment import EvidenceMatrix, evidence_matrix
from app.intelligence.assessment import (
    AssessmentConsent,
    AssessmentPreview,
    AssessmentSelection,
    AssessmentView,
    daily_jobs,
)
from app.intelligence.assessment import (
    preview as assessment_preview,
)
from app.intelligence.assessment import (
    view as assessment_view,
)
from app.intelligence.claims import recommend_claims
from app.intelligence.context import ProjectContextAssembler
from app.intelligence.contribution import (
    WitnessAttestation,
    WitnessCreate,
    WitnessReview,
    WitnessView,
    create_witness,
    witness_view,
)
from app.intelligence.graph import digest
from app.intelligence.models import (
    AlignmentJob,
    AnalysisJob,
    DiscussionEvent,
    FunctionalWitness,
    NegotiationIssue,
    ParticipantPreference,
    PreferenceObservation,
    ProposalReview,
)
from app.intelligence.policy import explicit_consensus
from app.intelligence.provider import PROMPT_VERSION
from app.intelligence.schemas import (
    AnalysisCreate,
    AnalysisFreshness,
    AnalysisView,
    ClaimRecommendations,
    DiscussionCreate,
    DiscussionView,
    DraftReview,
    IntelligenceView,
    IssueCreate,
    IssueView,
    LifecycleRequest,
    PreferenceCreate,
    Requirement,
    RequirementReview,
)
from app.intelligence.service import assert_current
from app.projects.access import project_access
from app.projects.models import ProjectParty
from app.work_items.models import MilestoneDraft, Proposal, Task
from app.work_items.router import create_proposal
from app.work_items.schemas import ProposalView

router = APIRouter(prefix="/api/v1", tags=["advisory intelligence"])


@router.get("/projects/{project_id}/intelligence/witnesses", response_model=list[WitnessView])
def witnesses(project_id: UUID, identity: Actor = Depends(actor), db: Session = Depends(database)):
    project_access(db, project_id, identity)
    rows = db.scalars(
        select(FunctionalWitness)
        .where(FunctionalWitness.project_id == project_id)
        .order_by(FunctionalWitness.created_at.desc(), FunctionalWitness.id)
        .limit(100)
    )
    return [witness_view(row) for row in rows]


@router.post(
    "/projects/{project_id}/intelligence/witnesses", response_model=WitnessView, status_code=201
)
def record_witness(
    project_id: UUID,
    payload: WitnessCreate,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    matrix = evidence_matrix(
        db, project_id, identity, request.app.state.registry, request.app.state.settings
    )
    return create_witness(db, project, identity, payload, matrix)


@router.post(
    "/projects/{project_id}/intelligence/witness-attestations",
    response_model=WitnessView,
    status_code=201,
)
def attest_witness(
    project_id: UUID,
    payload: WitnessAttestation,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    matrix = evidence_matrix(
        db, project_id, identity, request.app.state.registry, request.app.state.settings
    )
    return create_witness(db, project, identity, payload, matrix, request.app.state.settings)


@router.post(
    "/projects/{project_id}/intelligence/witness-reviews",
    response_model=WitnessView,
    status_code=201,
)
def review_witness(
    project_id: UUID,
    payload: WitnessReview,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    witness = db.get(FunctionalWitness, payload.witnessId)
    if not witness or witness.project_id != project_id:
        raise missing()
    if project.status == "ARCHIVED" or witness.report.get("kind") != "TEST_REPORT":
        raise conflict("Select an existing report in an active project.")
    if (
        len(
            list(
                db.scalars(
                    select(FunctionalWitness.id)
                    .where(FunctionalWitness.project_id == project_id)
                    .limit(100)
                )
            )
        )
        >= 100
    ):
        raise conflict("Witness quota reached.")
    report = {
        **payload.model_dump(mode="json"),
        "kind": "HUMAN_REVIEW",
        "reviewedReportHash": witness.report_hash,
    }
    fingerprint = digest(report)
    prior = db.scalar(
        select(FunctionalWitness).where(
            FunctionalWitness.project_id == project_id,
            FunctionalWitness.created_by == identity.user.id,
            FunctionalWitness.report_hash == fingerprint,
        )
    )
    if prior:
        return witness_view(prior)
    row = FunctionalWitness(
        project_id=project_id, created_by=identity.user.id, report=report, report_hash=fingerprint
    )
    db.add(row)
    db.flush()
    return witness_view(row)


@router.get("/projects/{project_id}/intelligence/evidence-matrix", response_model=EvidenceMatrix)
def evidence_review_matrix(
    project_id: UUID,
    request: Request,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    return evidence_matrix(
        db, project_id, identity, request.app.state.registry, request.app.state.settings
    )


@router.post(
    "/projects/{project_id}/intelligence/assessments/preview", response_model=AssessmentPreview
)
def preview_assessment(
    project_id: UUID,
    payload: AssessmentSelection,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    return assessment_preview(
        db, project_id, identity, request.app.state.registry, request.app.state.settings, payload
    )


@router.post(
    "/projects/{project_id}/intelligence/assessments",
    response_model=AssessmentView,
    status_code=202,
)
def enqueue_assessment(
    project_id: UUID,
    payload: AssessmentConsent,
    request: Request,
    idempotency_key: UUID = Header(alias="Idempotency-Key"),
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    selection = AssessmentSelection(
        obligationId=payload.obligationId,
        evidenceIds=sorted(payload.evidenceIds),
        selectedSpans=payload.selectedSpans,
        witnessIds=payload.witnessIds,
    )
    request_hash = digest({"key": str(idempotency_key)})
    existing = db.scalar(
        select(AlignmentJob).where(
            AlignmentJob.project_id == project_id,
            AlignmentJob.created_by == identity.user.id,
            AlignmentJob.request_hash == request_hash,
        )
    )
    settings = request.app.state.settings
    if existing:
        if (
            AssessmentSelection.model_validate(existing.selection) != selection
            or existing.context_hash != payload.previewHash
        ):
            raise conflict("Idempotency key belongs to a different assessment.")
        return assessment_view(db, existing, identity, request.app.state.registry, settings)
    if project.status == "ARCHIVED":
        raise conflict("Archived projects cannot request an assessment.")
    if not settings.ai_enabled:
        raise APIError(503, "AI_NOT_CONFIGURED", "An owner-configured provider is required.")
    db.scalar(select(User.id).where(User.id == identity.user.id).with_for_update())
    if daily_jobs(db, identity.user.id) >= settings.ai_daily_jobs_per_user:
        raise APIError(429, "AI_BUDGET_LIMIT", "Daily analysis request limit reached.")
    reviewed = assessment_preview(
        db, project_id, identity, request.app.state.registry, settings, selection
    )
    if reviewed.previewHash != payload.previewHash:
        raise conflict("Disclosure preview changed; review it again before sharing.")
    row = AlignmentJob(
        project_id=project_id,
        created_by=identity.user.id,
        session_id=identity.session.id,
        request_hash=request_hash,
        context_hash=reviewed.previewHash,
        selection=selection.model_dump(mode="json"),
        base_version=reviewed.agreementVersion,
        model=settings.ai_model,
        provider_id=digest({"endpoint": settings.ai_endpoint}),
        prompt_version=PROMPT_VERSION,
        trace={"requestLimit": 1},
    )
    db.add(row)
    db.flush()
    return assessment_view(db, row, identity, request.app.state.registry, settings)


@router.get("/projects/{project_id}/intelligence/assessments", response_model=list[AssessmentView])
def assessments(
    project_id: UUID,
    request: Request,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project_access(db, project_id, identity)
    rows = db.scalars(
        select(AlignmentJob)
        .where(AlignmentJob.project_id == project_id)
        .order_by(AlignmentJob.created_at.desc(), AlignmentJob.id)
        .limit(20)
    )
    return [
        assessment_view(db, row, identity, request.app.state.registry, request.app.state.settings)
        for row in rows
    ]


@router.post(
    "/projects/{project_id}/intelligence/assessments/{assessment_id}/cancel",
    response_model=AssessmentView,
)
def cancel_assessment(
    project_id: UUID,
    assessment_id: UUID,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project_access(db, project_id, identity, lock=True)
    row = db.scalar(
        select(AlignmentJob)
        .where(AlignmentJob.id == assessment_id, AlignmentJob.project_id == project_id)
        .with_for_update()
    )
    if row is None:
        raise missing()
    if row.created_by != identity.user.id:
        raise APIError(
            403, "ASSESSMENT_OWNER_REQUIRED", "Only the requester can cancel this disclosure."
        )
    if row.status != "CANCELLED":
        if row.status != "QUEUED":
            raise conflict("This assessment has started; disclosure cannot be recalled.")
        row.status, row.error_code = "CANCELLED", "OWNER_CANCELLED_BEFORE_DISCLOSURE"
        db.flush()
    return assessment_view(
        db, row, identity, request.app.state.registry, request.app.state.settings
    )


@router.get(
    "/projects/{project_id}/intelligence/claim-recommendations", response_model=ClaimRecommendations
)
def claim_recommendations(
    project_id: UUID,
    request: Request,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity)
    return recommend_claims(request.app.state.registry, project)


def sequence(db, project_id):
    return (
        db.scalar(
            select(func.max(DiscussionEvent.sequence)).where(
                DiscussionEvent.project_id == project_id
            )
        )
        or 0
    )


def issue_for(db, issue_id, project_id):
    issue = db.get(NegotiationIssue, issue_id)
    if issue is None or issue.project_id != project_id:
        raise missing()
    return issue


def analysis_view(row):
    return AnalysisView(
        id=row.id,
        issueId=row.issue_id,
        status=row.status,
        contextHash=row.context_hash,
        baseVersion=row.base_version,
        sequence=row.sequence,
        model=row.model,
        promptVersion=row.prompt_version,
        result=row.result,
        stageResults=row.stage_results or {},
        errorCode=row.error_code,
        trace=row.trace,
        createdAt=row.created_at.isoformat(),
    )


@router.get("/projects/{project_id}/intelligence", response_model=IntelligenceView)
def overview(
    project_id: UUID,
    request: Request,
    issueId: UUID | None = None,
    before: int | None = Query(default=None, ge=1, le=2147483647),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project_access(db, project_id, identity)
    if issueId:
        issue_for(db, issueId, project_id)
    watermark = sequence(db, project_id)
    events = db.scalars(
        select(DiscussionEvent)
        .where(DiscussionEvent.project_id == project_id)
        .where(DiscussionEvent.sequence <= watermark)
        .where(DiscussionEvent.sequence < before if before else True)
        .where(DiscussionEvent.issue_id == issueId if issueId else True)
        .order_by(DiscussionEvent.sequence.desc())
        .limit(100)
    ).all()
    issues = db.scalars(
        select(NegotiationIssue)
        .where(NegotiationIssue.project_id == project_id)
        .order_by(
            (NegotiationIssue.id == issueId).desc(),
            NegotiationIssue.created_at.desc(),
            NegotiationIssue.id,
        )
        .limit(30)
    ).all()
    jobs = db.scalars(
        select(AnalysisJob)
        .where(AnalysisJob.project_id == project_id)
        .where(AnalysisJob.issue_id == issueId if issueId else True)
        .order_by(AnalysisJob.created_at.desc())
        .limit(20)
    ).all()
    return IntelligenceView(
        events=[
            DiscussionView(
                id=e.id,
                sequence=e.sequence,
                participantId=e.participant_id,
                issueId=e.issue_id,
                baseVersion=e.base_version,
                message=e.message,
                link=e.source_link,
                observedAt=e.created_at.isoformat(),
            )
            for e in reversed(events)
        ],
        issues=[
            IssueView(
                id=i.id,
                title=i.title,
                preferences=[
                    {
                        "analysisId": str(p.analysis_id),
                        "optionId": p.option_id,
                        "participantId": str(p.participant_id),
                        "decision": p.decision,
                        "note": p.note,
                    }
                    for p in db.scalars(
                        select(ParticipantPreference)
                        .join(AnalysisJob)
                        .where(AnalysisJob.issue_id == i.id)
                        .order_by(ParticipantPreference.updated_at)
                    )
                ],
            )
            for i in issues
        ],
        analyses=[analysis_view(j) for j in jobs],
        providerConfigured=request.app.state.settings.ai_enabled,
        nextSequence=watermark,
    )


@router.get("/projects/{project_id}/intelligence/context", response_model=dict)
def context_preview(
    project_id: UUID,
    request: Request,
    issue_id: UUID | None = Query(default=None, alias="issueId"),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project_access(db, project_id, identity)
    if issue_id:
        issue_for(db, issue_id, project_id)
    context, fingerprint = ProjectContextAssembler().assemble(
        db, project_id, identity, request.app.state.registry, issue_id
    )
    return {"contextHash": fingerprint, "context": context}


@router.post(
    "/projects/{project_id}/intelligence/issues", response_model=IssueView, status_code=201
)
def create_issue(
    project_id: UUID,
    payload: IssueCreate,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    if project.status == "ARCHIVED":
        raise conflict("Archived projects cannot open negotiation issues.")
    row = NegotiationIssue(project_id=project_id, title=payload.title, created_by=identity.user.id)
    db.add(row)
    db.flush()
    return IssueView(id=row.id, title=row.title, preferences=[])


@router.get(
    "/projects/{project_id}/intelligence/discussion/{event_id}/original",
    response_model=Requirement,
)
def review_original(
    project_id: UUID,
    event_id: UUID,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    """Return the exact reviewed suggestion even after it leaves the recent jobs window."""
    project_access(db, project_id, identity)
    event = db.get(DiscussionEvent, event_id)
    if not event or event.project_id != project_id:
        raise missing()
    link = event.source_link or {}
    if link.get("kind") != "REQUIREMENT":
        raise missing()
    job = db.get(AnalysisJob, UUID(link["targetId"]))
    if (
        not job
        or job.project_id != project_id
        or job.issue_id != event.issue_id
        or job.base_version != event.base_version
        or not job.result
    ):
        raise missing()
    for requirement in job.result["analysis"]["requirements"]:
        if requirement["id"] == link["requirementId"]:
            return requirement
    raise missing()


def discussion_link(db: Session, project_id: UUID, payload: DiscussionCreate) -> dict | None:
    """Resolve a pointer under the project lock. A review is only a participant statement."""
    link = payload.link
    if link is None:
        return None
    if isinstance(link, RequirementReview):
        job = db.get(AnalysisJob, link.targetId)
        if (
            not job
            or job.project_id != project_id
            or job.issue_id != payload.issueId
            or job.status != "SUCCEEDED"
            or not job.result
            or not any(
                r["id"] == link.requirementId for r in job.result["analysis"]["requirements"]
            )
        ):
            raise missing()
        if job.base_version != payload.baseVersion:
            raise conflict("This requirement belongs to an earlier agreement.")
    elif not isinstance(link, LifecycleRequest):
        entity = {
            "TASK": Task,
            "MILESTONE": MilestoneDraft,
            "EVIDENCE": Evidence,
            "PROPOSAL": Proposal,
        }[link.kind]
        if not db.scalar(
            select(entity.id).where(entity.id == link.targetId, entity.project_id == project_id)
        ):
            raise missing()
    return link.model_dump(mode="json")


@router.post(
    "/projects/{project_id}/intelligence/discussion", response_model=DiscussionView, status_code=201
)
def discuss(
    project_id: UUID,
    payload: DiscussionCreate,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    current_sequence = sequence(db, project_id)
    if project.status == "ARCHIVED" or payload.baseVersion != str(int(project.active_version)):
        raise conflict("Discussion base version is stale or project is archived.")
    if current_sequence != payload.expectedSequence:
        raise conflict("Discussion changed; refresh before posting.")
    if payload.issueId:
        issue_for(db, payload.issueId, project_id)
    row = DiscussionEvent(
        project_id=project_id,
        sequence=current_sequence + 1,
        issue_id=payload.issueId,
        participant_id=identity.user.id,
        base_version=payload.baseVersion,
        message=payload.message,
        source_link=discussion_link(db, project_id, payload),
    )
    db.add(row)
    db.flush()
    return DiscussionView(
        id=row.id,
        sequence=row.sequence,
        participantId=row.participant_id,
        issueId=row.issue_id,
        baseVersion=row.base_version,
        message=row.message,
        link=row.source_link,
        observedAt=row.created_at.isoformat(),
    )


@router.post(
    "/projects/{project_id}/intelligence/analyses", response_model=AnalysisView, status_code=202
)
def enqueue(
    project_id: UUID,
    payload: AnalysisCreate,
    request: Request,
    idempotency_key: UUID = Header(alias="Idempotency-Key"),
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    project = project_access(db, project_id, identity, lock=True)
    issue_for(db, payload.issueId, project_id)
    request_hash = digest({"key": str(idempotency_key)})
    existing = db.scalar(
        select(AnalysisJob).where(
            AnalysisJob.project_id == project_id,
            AnalysisJob.created_by == identity.user.id,
            AnalysisJob.request_hash == request_hash,
        )
    )
    if existing:
        if (
            existing.issue_id != payload.issueId
            or existing.sequence != payload.expectedSequence
            or existing.base_version != payload.baseVersion
            or existing.trace.get("requestLimit", 4) != payload.maxProviderRequests
        ):
            raise conflict("Idempotency key belongs to a different analysis request.")
        return analysis_view(existing)
    if project.status == "ARCHIVED":
        raise conflict("Archived projects cannot request analysis.")
    settings = request.app.state.settings
    if not settings.ai_enabled:
        raise APIError(503, "AI_NOT_CONFIGURED", "An owner-configured model provider is required.")
    # Serialize the per-user budget across different project locks.
    db.scalar(select(User.id).where(User.id == identity.user.id).with_for_update())
    daily = daily_jobs(db, identity.user.id)
    if daily >= settings.ai_daily_jobs_per_user:
        raise APIError(429, "AI_BUDGET_LIMIT", "Daily analysis request limit reached.")
    context, fingerprint = ProjectContextAssembler().assemble(
        db, project_id, identity, request.app.state.registry, payload.issueId
    )
    if (
        context["discussionSequence"] != payload.expectedSequence
        or context["baseVersion"] != payload.baseVersion
    ):
        raise conflict("Analysis input changed; refresh the project context.")
    if not db.scalar(
        select(DiscussionEvent.id).where(
            DiscussionEvent.project_id == project_id, DiscussionEvent.issue_id == payload.issueId
        )
    ):
        raise conflict("Post a request to this issue before analysis.")
    duplicate = db.scalar(
        select(AnalysisJob)
        .where(
            AnalysisJob.project_id == project_id,
            AnalysisJob.issue_id == payload.issueId,
            AnalysisJob.context_hash == fingerprint,
            AnalysisJob.model == settings.ai_model,
            AnalysisJob.prompt_version == PROMPT_VERSION,
            AnalysisJob.trace["providerId"].astext == digest({"endpoint": settings.ai_endpoint}),
            AnalysisJob.status.in_(["QUEUED", "RUNNING", "SUCCEEDED"]),
        )
        .order_by(AnalysisJob.created_at.desc())
        .limit(1)
    )
    if duplicate:
        if (
            duplicate.status != "SUCCEEDED"
            and duplicate.trace.get("requestLimit", 4) > payload.maxProviderRequests
        ):
            raise conflict("The running snapshot has a higher request limit; wait for its result.")
        return analysis_view(duplicate)
    row = AnalysisJob(
        project_id=project_id,
        issue_id=payload.issueId,
        created_by=identity.user.id,
        session_id=identity.session.id,
        sequence=payload.expectedSequence,
        base_version=payload.baseVersion,
        request_hash=request_hash,
        context_hash=fingerprint,
        context=context,
        graph={"nodes": context["sources"], "edges": context["edges"]},
        model=settings.ai_model,
        prompt_version=PROMPT_VERSION,
        trace={
            "providerId": digest({"endpoint": settings.ai_endpoint}),
            "requestLimit": payload.maxProviderRequests,
        },
    )
    db.add(row)
    db.flush()
    return analysis_view(row)


@router.get("/intelligence/analyses/{analysis_id}/freshness", response_model=AnalysisFreshness)
def analysis_freshness(
    analysis_id: UUID,
    request: Request,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    job = db.get(AnalysisJob, analysis_id)
    if job is None:
        raise missing()
    project = project_access(db, job.project_id, identity)  # ACL before RPC/context assembly
    state = "INCOMPLETE"
    if project.status == "ARCHIVED":
        state = "STALE"
    elif job.status == "SUCCEEDED":
        try:
            assert_current(db, job, request.app.state.registry, identity)
            state = "CURRENT"
        except APIError as exc:
            if exc.status == 409:
                state = "STALE"
            elif exc.status == 503:
                state = "UNAVAILABLE"
            else:
                raise
    return AnalysisFreshness(analysisId=job.id, state=state, actionable=state == "CURRENT")


def usable_job(db, analysis_id, identity, registry):
    job = db.get(AnalysisJob, analysis_id)
    if job is None:
        raise missing()
    project = project_access(db, job.project_id, identity, lock=True)
    if job.status != "SUCCEEDED":
        raise conflict("A successful current analysis is required.")
    if project.status == "ARCHIVED":
        raise conflict("The project is archived.")
    assert_current(db, job, registry, identity)
    return job


@router.post("/intelligence/analyses/{analysis_id}/preferences", response_model=dict)
def preference(
    analysis_id: UUID,
    payload: PreferenceCreate,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    job = usable_job(db, analysis_id, identity, request.app.state.registry)
    if payload.analysisId != job.id:
        raise conflict("Preference analysis does not match.")
    options = (job.result.get("mediation") or {}).get("options", [])
    if payload.optionId not in {o["id"] for o in options}:
        raise APIError(422, "UNKNOWN_OPTION", "Review a current option first.")
    row = db.get(ParticipantPreference, (job.id, payload.optionId, identity.user.id))
    if row is None:
        row = ParticipantPreference(
            analysis_id=job.id, option_id=payload.optionId, participant_id=identity.user.id
        )
        db.add(row)
    row.decision, row.note, row.updated_at = payload.decision, payload.note, datetime.now(UTC)
    db.add(
        PreferenceObservation(
            analysis_id=job.id,
            participant_id=identity.user.id,
            option_id=payload.optionId,
            decision=payload.decision,
            note=payload.note,
        )
    )
    db.flush()
    parties = [
        str(p)
        for p in db.scalars(
            select(ProjectParty.user_id).where(ProjectParty.project_id == job.project_id)
        )
    ]
    preferences = [
        {"participantId": str(p.participant_id), "optionId": p.option_id, "decision": p.decision}
        for p in db.scalars(
            select(ParticipantPreference).where(ParticipantPreference.analysis_id == job.id)
        )
    ]
    return explicit_consensus(parties, preferences, payload.optionId)


@router.get("/intelligence/analyses/{analysis_id}/preference-history", response_model=list[dict])
def preference_history(
    analysis_id: UUID, identity: Actor = Depends(actor), db: Session = Depends(database)
):
    job = db.get(AnalysisJob, analysis_id)
    if job is None:
        raise missing()
    project_access(db, job.project_id, identity)
    return [
        {
            "id": str(row.id),
            "participantId": str(row.participant_id),
            "optionId": row.option_id,
            "decision": row.decision,
            "note": row.note,
            "observedAt": row.observed_at.isoformat(),
            "agreementVersion": job.base_version,
            "analysisId": str(job.id),
            "historicalBackfill": False,
        }
        for row in db.scalars(
            select(PreferenceObservation)
            .where(PreferenceObservation.analysis_id == analysis_id)
            .order_by(PreferenceObservation.observed_at, PreferenceObservation.id)
            .limit(200)
        )
    ]


@router.post("/intelligence/analyses/{analysis_id}/reviews", response_model=ProposalView | None)
def review(
    analysis_id: UUID,
    payload: DraftReview,
    request: Request,
    identity: Actor = Depends(mutation),
    db: Session = Depends(database),
):
    job = usable_job(db, analysis_id, identity, request.app.state.registry)
    if payload.expectedContextHash != job.context_hash:
        raise conflict("Review refers to a different context.")
    if payload.decision != "REJECT" and (
        payload.proposal is None or payload.proposal.baseVersion != job.base_version
    ):
        raise conflict("Review an explicit proposal at the current base version.")
    if payload.proposal and not any(payload.proposal.changes.model_dump().values()):
        raise APIError(422, "EMPTY_PROPOSAL", "Review a concrete prospective change.")
    created = None
    if payload.decision == "SUBMIT":
        previous = db.scalar(
            select(ProposalReview)
            .where(ProposalReview.analysis_id == job.id, ProposalReview.decision == "SUBMIT")
            .limit(1)
        )
        if previous:
            raise conflict("This analysis already submitted a proposal; review it in governance.")
        # Explicit authenticated human action, reusing all existing funded/RPC/role checks.
        created = create_proposal(job.project_id, payload.proposal, request, identity, db)
    db.add(
        ProposalReview(
            analysis_id=job.id,
            participant_id=identity.user.id,
            decision=payload.decision,
            payload=payload.proposal.model_dump() if payload.proposal else None,
            proposal_id=created.id if created else None,
        )
    )
    return created
