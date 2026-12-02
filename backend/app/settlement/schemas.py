from typing import Literal
from uuid import UUID

from pydantic import Field, model_validator

from app.agreements.manifest import UInt, integer
from app.api.schemas import ApiUUID, Input
from app.protocol.schemas import Address, Bytes32

Action = Literal[
    "APPROVE_TOKEN", "FUND", "ANCHOR", "SUBMIT", "ACCEPT", "DISPUTE", "RESOLVE", "CLAIM", "TIMEOUT"
]


class IntentCreate(Input):
    action: Action
    milestoneId: Bytes32 | None = None
    payee: Address | None = None
    batchId: ApiUUID | None = None
    root: Bytes32 | None = None
    reasonHash: Bytes32 | None = None
    awardPayeeUnits: UInt | None = None
    decisionHash: Bytes32 | None = None

    @model_validator(mode="after")
    def arguments(self):
        expected = {
            "APPROVE_TOKEN": {"milestoneId"},
            "FUND": {"milestoneId"},
            "ANCHOR": {"batchId"},
            "SUBMIT": {"milestoneId", "root"},
            "ACCEPT": {"milestoneId", "payee"},
            "DISPUTE": {"milestoneId", "payee", "reasonHash"},
            "RESOLVE": {"milestoneId", "payee", "awardPayeeUnits", "decisionHash"},
            "CLAIM": {"milestoneId", "payee"},
            "TIMEOUT": {"milestoneId", "payee"},
        }[self.action]
        provided = {k for k, v in self.model_dump().items() if k != "action" and v is not None}
        if provided != expected:
            raise ValueError("Use exactly the required arguments for this action")
        if self.awardPayeeUnits is not None:
            integer(self.awardPayeeUnits)
        return self


class WalletTransaction(Input):
    chainId: int
    to: Address
    data: str
    value: Literal["0"] = "0"
    expectedFrom: Address
    gasEstimate: UInt
    summary: dict[str, str]


class BroadcastView(Input):
    txHash: Bytes32
    nonce: UInt
    replacesHash: Bytes32 | None


class IntentView(Input):
    id: UUID
    action: Action
    status: Literal["PREPARED", "PENDING", "CONFIRMED", "REVERTED", "REORGED", "EXPIRED", "UNKNOWN"]
    txHash: Bytes32 | None
    expiresAt: str
    transaction: WalletTransaction
    broadcasts: list[BroadcastView] = Field(default_factory=list)


class TrancheView(Input):
    payee: Address
    amount: UInt
    fallbackPayeeBps: UInt
    state: Literal[
        "NONE", "FUNDED", "SUBMITTED", "ACCEPTED", "DISPUTED", "RESOLVED", "SETTLED", "REFUNDED"
    ]
    submissionRoot: Bytes32
    submittedAt: UInt
    acceptedAt: UInt
    disputedAt: UInt
    awardPayee: UInt
    reasonHash: Bytes32
    decisionHash: Bytes32
    fallbackResolution: bool
    paid: UInt
    refunded: UInt


class MilestoneSnapshot(Input):
    milestoneId: Bytes32
    version: UInt
    termsHash: Bytes32
    budget: UInt
    submissionDeadline: UInt
    reviewSeconds: UInt
    challengeSeconds: UInt
    resolutionSeconds: UInt
    client: Address
    resolver: Address
    payees: list[Address]
    outstanding: UInt
    paid: UInt
    refunded: UInt
    tranches: list[TrancheView]


class SettlementView(Input):
    chainId: int
    escrow: Address
    token: Address
    confirmedBlock: int
    blockHash: Bytes32
    milestones: list[MilestoneSnapshot]
    globalTokenBalance: UInt
    globalOutstanding: UInt
    summary: dict[str, UInt]


class DisputeDraft(Input):
    milestoneId: Bytes32
    payee: Address
    rationale: str = Field(min_length=1, max_length=16000)
    evidenceIds: list[Bytes32] = Field(default_factory=list, max_length=100)
    awardPayeeUnits: UInt | None = None


class DisputeCase(Input):
    id: UUID | None
    milestoneId: Bytes32
    tranche: TrancheView
    reasonDocumentMissing: bool


class DisputePage(Input):
    items: list[DisputeCase]
    nextCursor: None = None
    confirmedBlock: int
    blockHash: Bytes32


class DocumentView(Input):
    id: UUID
    kind: Literal["REASON", "RESPONSE", "DECISION"]
    hash: Bytes32
    canonicalDocument: str
    financialActionExecuted: Literal[False] = False
