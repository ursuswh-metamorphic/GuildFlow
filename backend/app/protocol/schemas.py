"""Wire-format validation only; these DTOs do not attest provenance or authorize writes."""

from enum import StrEnum
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Bytes32 = Annotated[str, StringConstraints(strict=True, pattern=r"^0x[0-9a-f]{64}$")]
Address = Annotated[str, StringConstraints(strict=True, pattern=r"^0x[0-9a-f]{40}$")]


class UIntModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Amount(UIntModel):
    units: Annotated[str, StringConstraints(strict=True, pattern=r"^(0|[1-9][0-9]*)$")]

    @model_validator(mode="after")
    def uint256(self) -> "Amount":
        if len(self.units) > 78 or int(self.units) >= 2**256:
            raise ValueError("Amount exceeds uint256")
        return self


class VerificationLevel(StrEnum):
    RECORDED = "RECORDED"
    SOURCE_VERIFIED = "SOURCE_VERIFIED"


class EvidenceRecord(UIntModel):
    schemaVersion: Literal["1"] = "1"
    evidenceId: Bytes32
    projectId: Bytes32
    milestoneId: Bytes32
    taskId: str
    contributor: Address
    sourceType: Literal["GITHUB_PR", "GITHUB_COMMIT", "UPLOAD"]
    sourceId: str = Field(min_length=1, max_length=256)
    sourceRevision: str = Field(min_length=1, max_length=256)
    sourceActorId: str | None
    observedAt: Annotated[str, StringConstraints(strict=True, pattern=r"^(0|[1-9][0-9]*)$")]
    verificationLevel: Literal["RECORDED", "SOURCE_VERIFIED"]
    contentHash: Bytes32
    supersedes: Bytes32 | None
    summary: str = Field(max_length=2000)

    @model_validator(mode="after")
    def protocol_values(self) -> "EvidenceRecord":
        if str(UUID(self.taskId)) != self.taskId:
            raise ValueError("taskId must be canonical UUID")
        if len(self.observedAt) > 20 or int(self.observedAt) >= 2**64:
            raise ValueError("observedAt exceeds uint64")
        if self.contributor == "0x" + "0" * 40:
            raise ValueError("Contributor must be nonzero")
        return self
