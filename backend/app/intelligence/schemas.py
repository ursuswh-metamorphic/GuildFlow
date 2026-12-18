from typing import Literal

from pydantic import Field, model_validator

from app.agreements.manifest import UInt
from app.api.schemas import ApiUUID, Input
from app.protocol.schemas import Address, Bytes32
from app.work_items.schemas import ProposalCreate


class Citation(Input):
    sourceId: str = Field(min_length=1, max_length=180)
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    quote: str = Field(min_length=1, max_length=4000)


class Requirement(Input):
    id: str = Field(pattern=r"^R[1-9][0-9]{0,2}$")
    statement: str = Field(min_length=1, max_length=2000)
    classification: Literal["FUNCTIONAL", "NON_FUNCTIONAL", "CONSTRAINT"]
    citations: list[Citation] = Field(min_length=1, max_length=8)
    uncertainties: list[str] = Field(max_length=10)


class Relation(Input):
    source: str = Field(min_length=1, max_length=180)
    target: str = Field(min_length=1, max_length=180)
    kind: Literal["DEPENDS_ON", "DUPLICATES", "CONTRADICTS", "RELATES_TO"]
    explanation: str = Field(min_length=1, max_length=2000)


class ScopeFinding(Input):
    label: Literal[
        "IN_SCOPE", "OUT_OF_SCOPE", "CONFLICTING", "AMBIGUOUS", "INSUFFICIENT_INFORMATION"
    ]
    explanation: str = Field(min_length=1, max_length=3000)
    agreementCitations: list[Citation] = Field(max_length=8)
    affectedSourceIds: list[str] = Field(max_length=30)


class AnalysisOutput(Input):
    requirements: list[Requirement] = Field(max_length=40)
    relations: list[Relation] = Field(max_length=80)
    scope: ScopeFinding
    questions: list[str] = Field(max_length=12)

    @model_validator(mode="after")
    def unique_ids(self):
        ids = [item.id for item in self.requirements]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate candidate IDs")
        return self


class Grounding(Input):
    requirementId: str = Field(pattern=r"^R[1-9][0-9]{0,2}$")
    status: Literal["SUPPORTED", "CONTRADICTED", "AMBIGUOUS", "INSUFFICIENT"]
    explanation: str = Field(min_length=1, max_length=2000)


class GroundingOutput(Input):
    assessments: list[Grounding] = Field(max_length=40)


class WhenOutput(Input):
    decision: Literal["NO_INTERVENTION", "CLARIFY", "SURFACE_CONFLICT", "OFFER_OPTIONS"]
    explanation: str = Field(min_length=1, max_length=2000)
    sourceIds: list[str] = Field(max_length=12)


class NegotiationOption(Input):
    id: str = Field(pattern=r"^O[1-5]$")
    title: str = Field(min_length=1, max_length=160)
    description: str = Field(min_length=1, max_length=3000)


class HowOutput(Input):
    message: str = Field(min_length=1, max_length=3000)
    options: list[NegotiationOption] = Field(max_length=5)
    questions: list[str] = Field(max_length=8)
    proposal: ProposalCreate | None

    @model_validator(mode="after")
    def unique_options(self):
        if len({o.id for o in self.options}) != len(self.options):
            raise ValueError("Duplicate options")
        return self


class WorkLink(Input):
    kind: Literal["TASK", "MILESTONE", "PROPOSAL"]
    targetId: ApiUUID


class EvidenceLink(Input):
    kind: Literal["EVIDENCE"]
    targetId: Bytes32


class RequirementReview(Input):
    kind: Literal["REQUIREMENT"]
    targetId: ApiUUID
    requirementId: str = Field(pattern=r"^R[1-9][0-9]{0,2}$")
    decision: Literal["CORRECT", "REJECT", "APPROVE"]


class LifecycleRequest(Input):
    kind: Literal["REQUEST_COMPLETION", "REQUEST_CANCELLATION"]


DiscussionLink = WorkLink | EvidenceLink | RequirementReview | LifecycleRequest


class DiscussionCreate(Input):
    link: DiscussionLink | None = None

    @model_validator(mode="after")
    def validate_comment(self):
        if not self.message.strip() or "\x00" in self.message:
            raise ValueError("Provide a discussion message")
        if self.link and not self.issueId:
            raise ValueError("Choose an issue for linked discussion")
        return self

    expectedSequence: int = Field(ge=0)
    baseVersion: str = Field(pattern=r"^(0|[1-9][0-9]{0,77})$")
    issueId: ApiUUID | None = None
    message: str = Field(min_length=1, max_length=8000)


class IssueCreate(Input):
    title: str = Field(min_length=1, max_length=160)


class AnalysisCreate(Input):
    issueId: ApiUUID
    expectedSequence: int = Field(ge=1)
    baseVersion: str = Field(pattern=r"^(0|[1-9][0-9]{0,77})$")
    shareAuthorizedText: Literal[True]
    maxProviderRequests: int = Field(default=4, ge=1, le=4, strict=True)


class PreferenceCreate(Input):
    analysisId: ApiUUID
    optionId: str = Field(pattern=r"^O[1-5]$")
    decision: Literal["PREFER", "APPROVE", "DISAGREE", "WITHDRAW"]
    note: str = Field(default="", max_length=2000)


class DraftReview(Input):
    expectedContextHash: str = Field(pattern=r"^[0-9a-f]{64}$")
    decision: Literal["REJECT", "SAVE", "SUBMIT"]
    reviewed: Literal[True]
    proposal: ProposalCreate | None = None


class DiscussionView(Input):
    link: DiscussionLink | None = None
    id: ApiUUID
    sequence: int
    participantId: ApiUUID
    issueId: ApiUUID | None
    baseVersion: str
    message: str
    observedAt: str


class AnalysisView(Input):
    id: ApiUUID
    issueId: ApiUUID
    status: str
    contextHash: str
    baseVersion: str
    sequence: int
    model: str | None
    promptVersion: str
    result: "AnalysisResult | None"
    stageResults: "StageResults" = Field(default_factory=lambda: StageResults())
    errorCode: str | None
    trace: dict
    createdAt: str


class AnalysisFreshness(Input):
    analysisId: ApiUUID
    state: Literal["CURRENT", "STALE", "UNAVAILABLE", "INCOMPLETE"]
    actionable: bool


class IssueView(Input):
    id: ApiUUID
    title: str
    preferences: list["PreferenceView"]


class PreferenceView(Input):
    analysisId: ApiUUID
    optionId: str
    participantId: ApiUUID
    decision: Literal["PREFER", "APPROVE", "DISAGREE", "WITHDRAW"]
    note: str


class IntelligenceView(Input):
    events: list[DiscussionView]
    issues: list[IssueView]
    analyses: list[AnalysisView]
    providerConfigured: bool
    nextSequence: int
    advisoryOnly: Literal[True] = True


class ImpactEdge(Input):
    source: str
    target: str
    kind: str
    provenance: str


class ImpactView(Input):
    sourceId: str
    level: Literal["DIRECT", "INDIRECT"]
    path: list[ImpactEdge]


class StageResults(Input):
    analysis: AnalysisOutput | None = None
    grounding: GroundingOutput | None = None
    impacts: list[ImpactView] | None = None
    when: WhenOutput | None = None
    mediation: HowOutput | None = None


class AnalysisResult(Input):
    analysis: AnalysisOutput
    grounding: GroundingOutput
    impacts: list[ImpactView]
    acceptedObligations: list[str] = Field(max_length=0)
    humanReviewRequired: Literal[True]
    estimates: dict[str, None]
    evidenceAlignment: Literal["NOT_ASSESSED_PRIVATE_BYTES_WITHHELD"]
    when: WhenOutput
    mediation: HowOutput | None


class ClaimRecommendation(Input):
    milestoneId: Bytes32
    agreementVersion: UInt
    payee: Address
    client: Address
    payeeUnits: UInt
    refundUnits: UInt
    state: Literal["ACCEPTED", "RESOLVED"]
    relevantDeadline: UInt | None
    eligibilityReason: Literal["ACCEPTED_CHALLENGE_WINDOW_ELAPSED", "RESOLVED_AWARD_FINAL"]
    requiredHumanAction: Literal["REVIEW_ESCROW_AND_AUTHORIZE_WALLET"]


class ClaimRecommendations(Input):
    projectId: ApiUUID
    escrow: Address
    token: Address
    chainId: int
    confirmedBlock: int
    blockHash: Bytes32
    items: list[ClaimRecommendation]
    advisoryOnly: Literal[True]
    executionAuthorized: Literal[False]
