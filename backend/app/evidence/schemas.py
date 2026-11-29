from typing import Any, Literal
from uuid import UUID

from pydantic import Field

from app.api.schemas import ApiUUID, Input
from app.protocol.schemas import Address, Bytes32, EvidenceRecord


class EvidenceImport(Input):
    integrationId: ApiUUID
    pullNumber: int = Field(gt=0, lt=2**31)
    taskId: ApiUUID
    summary: str = Field(default="", max_length=2000)


class EvidenceView(Input):
    id: Bytes32
    record: EvidenceRecord
    canonicalRecord: str
    recordHash: Bytes32
    contentHash: Bytes32
    source: dict[str, Any]
    acceptance: Literal["ON_CHAIN_SUBMISSION_FACT_SEPARATE"]


class EvidenceInclusion(EvidenceView):
    leaf: Bytes32
    proof: list[Bytes32]


class EvidencePage(Input):
    items: list[EvidenceView]
    nextCursor: Bytes32 | None


class BatchCreate(Input):
    recordIds: list[Bytes32] = Field(min_length=1, max_length=100)


class BatchView(Input):
    id: UUID
    projectId: Bytes32
    milestoneId: Bytes32
    contributor: Address
    root: Bytes32
    status: Literal["BUILT", "CONFIRMED", "REORGED"]
    chainId: int
    registry: Address | None
    registryCodeHash: Bytes32 | None
    txHash: Bytes32 | None
    blockNumber: int | None
    blockHash: Bytes32 | None
    records: list[EvidenceInclusion]


class ProofCheck(Input):
    batchId: ApiUUID
    record: EvidenceRecord
    proof: list[Bytes32] = Field(max_length=20)


class ProofResult(Input):
    integrityValid: bool
    anchorConfirmed: bool
    qualityOrAuthorshipProven: Literal[False] = False
