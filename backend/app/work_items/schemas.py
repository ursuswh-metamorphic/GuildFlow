from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import Field, model_validator

from app.agreements.manifest import Milestone, UInt
from app.api.schemas import ApiUUID, Input
from app.protocol.schemas import Bytes32


class MilestoneCreate(Input):
    expectedRevision: int = Field(default=0, ge=0, le=1000000)
    milestone: Milestone


class MilestoneView(Input):
    id: UUID
    revision: int
    milestone: Milestone
    requiresAmendment: bool


class TaskCreate(Input):
    description: str = Field(default="", max_length=8000)
    dueDate: date | None = Field(default=None, strict=False)
    milestoneId: Bytes32
    assigneeId: ApiUUID
    title: str = Field(min_length=1, max_length=160)
    acceptanceCriteria: str = Field(min_length=1, max_length=32000)


class TaskUpdate(Input):
    description: str | None = Field(default=None, max_length=8000)
    dueDate: date | None = Field(default=None, strict=False)
    expectedRevision: int = Field(ge=1)
    assigneeId: ApiUUID | None = None
    title: str | None = Field(default=None, min_length=1, max_length=160)
    acceptanceCriteria: str | None = Field(default=None, min_length=1, max_length=32000)
    status: Literal["TODO", "IN_PROGRESS", "SUBMITTED", "ACCEPTED"] | None = None


class TaskView(TaskCreate):
    id: UUID
    status: Literal["TODO", "IN_PROGRESS", "SUBMITTED", "ACCEPTED"]
    revision: int
    financialAcceptance: Literal[False] = False


class ProposalChanges(Input):
    scope: str | None = Field(default=None, min_length=1, max_length=32000)
    acceptanceCriteria: str | None = Field(default=None, min_length=1, max_length=32000)
    milestones: list[Milestone] = Field(default_factory=list, max_length=100)
    removeMilestoneIds: list[Bytes32] = Field(default_factory=list, max_length=100)

    @model_validator(mode="after")
    def distinct(self):
        ids = [m.milestoneId for m in self.milestones]
        if len(ids) != len(set(ids)) or len(self.removeMilestoneIds) != len(
            set(self.removeMilestoneIds)
        ):
            raise ValueError("Proposal milestone IDs must be unique")
        if set(ids) & set(self.removeMilestoneIds):
            raise ValueError("A proposal cannot revise and remove the same milestone")
        return self


class ProposalCreate(Input):
    type: Literal["SCOPE", "MILESTONE", "AMENDMENT"]
    baseVersion: UInt
    changes: ProposalChanges
    rationale: str = Field(min_length=1, max_length=16000)


class VoteInput(Input):
    vote: Literal["YES", "NO", "ABSTAIN"]
    note: str = Field(default="", max_length=2000)


class VoteView(VoteInput):
    voterId: UUID


class ProposalView(ProposalCreate):
    id: UUID
    status: Literal["OPEN", "APPROVED", "REJECTED", "APPLIED", "STALE"]
    votes: list[VoteView]
    electorate: list[UUID]
    advisoryOnly: Literal[True] = True
