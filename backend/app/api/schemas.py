from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    field_validator,
)

from app.agreements.manifest import AgreementManifest, UInt
from app.auth.crypto import normalize_address
from app.protocol.schemas import Address, Bytes32

WalletAddress = Annotated[str, AfterValidator(normalize_address)]
ApiUUID = Annotated[UUID, BeforeValidator(lambda v: UUID(v) if isinstance(v, str) else v)]
SecretToken = Annotated[str, StringConstraints(strict=True, pattern=r"^[A-Za-z0-9_-]{43}$")]
Signature = Annotated[str, StringConstraints(strict=True, pattern=r"^0x[0-9a-fA-F]{130}$")]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    @field_validator("*")
    @classmethod
    def valid_unicode(cls, value):
        if isinstance(value, str) and any(0xD800 <= ord(char) <= 0xDFFF for char in value):
            raise ValueError("Use valid Unicode text")
        return value


class LoginRequest(Input):
    email: EmailStr


class LoginVerify(Input):
    token: SecretToken


class MessageResponse(BaseModel):
    status: str


class UserView(BaseModel):
    id: UUID
    email: str
    displayName: str


class WalletView(BaseModel):
    id: UUID
    chainId: int
    address: Address


class IdentityView(BaseModel):
    user: UserView
    wallets: list[WalletView]
    csrfToken: str


class WalletChallengeRequest(Input):
    chainId: int = Field(gt=0, lt=2**31)
    address: WalletAddress


class WalletChallengeView(BaseModel):
    id: UUID
    message: str
    expiresAt: str


class WalletVerify(Input):
    challengeId: ApiUUID
    message: str = Field(min_length=1, max_length=3000)
    signature: Signature


class GuildCreate(Input):
    name: str = Field(min_length=1, max_length=160)


class GuildView(BaseModel):
    id: UUID
    name: str
    role: Literal["admin", "member"]


class GuildRoleUpdate(Input):
    role: Literal["admin", "member"]


class MemberView(BaseModel):
    user: UserView
    role: Literal["admin", "member"]


class InviteCreate(Input):
    email: EmailStr
    role: Literal["admin", "member", "CLIENT", "CONTRIBUTOR", "RESOLVER"]
    projectId: ApiUUID | None = None


class InviteView(BaseModel):
    id: UUID
    expiresAt: str
    status: Literal["sent"] = "sent"


class InviteAccept(Input):
    token: SecretToken
    walletAddress: WalletAddress | None = None


class ProjectCreate(Input):
    name: str = Field(min_length=1, max_length=160)
    chainId: int = Field(gt=0, lt=2**31)
    leadWalletAddress: WalletAddress


class PartyInput(Input):
    userId: ApiUUID
    walletAddress: WalletAddress
    role: Literal["CLIENT", "CONTRIBUTOR", "RESOLVER"]


class PartiesUpdate(Input):
    parties: list[PartyInput] = Field(min_length=4, max_length=7)


class ProjectView(BaseModel):
    id: UUID
    guildId: UUID
    name: str
    chainId: int
    chainProjectId: Bytes32 | None
    registry: Address | None
    escrow: Address | None
    evidenceRegistry: Address | None = None
    token: Address | None
    status: Literal["DRAFT", "ACTIVE", "ARCHIVED"]
    leadUserId: UUID
    activeVersion: str
    parties: list[PartyInput]
    financialSummary: None = None  # Settlement is not implemented; do not invent zero balances.


class Page[T](BaseModel):
    items: list[T]
    nextCursor: UUID | None


class FreezeRequest(Input):
    baseVersion: UInt
    manifest: AgreementManifest
    proposalId: ApiUUID | None = None


class AgreementImport(Input):
    manifest: AgreementManifest


class SignatureRequest(Input):
    signer: WalletAddress
    signature: Signature


class SignatureView(BaseModel):
    signer: Address
    signature: str


class TermsView(BaseModel):
    milestoneId: Bytes32
    leaf: Bytes32
    proof: list[Bytes32]
    values: list[Any]


class AgreementView(BaseModel):
    id: UUID
    projectId: UUID
    version: str
    status: Literal["SIGNING", "SUBMITTED", "ACTIVE", "SUPERSEDED", "STALE"]
    manifest: AgreementManifest
    canonicalManifest: str
    manifestHash: Bytes32
    termsRoot: Bytes32
    partiesHash: Bytes32
    typedDigest: Bytes32
    typedData: dict[str, Any]
    terms: list[TermsView]
    signatures: list[SignatureView]
    confirmedTx: Bytes32 | None
    confirmedBlock: int | None
    confirmedBlockHash: Bytes32 | None
    historicalConfirmation: dict[str, Any] | None = None


class ActivationView(BaseModel):
    agreementId: UUID
    chainId: int
    to: Address
    data: str
    value: Literal["0"] = "0"
    expectedFrom: Address
    gasEstimate: str
    summary: dict[str, str]


class ConfirmationRequest(Input):
    txHash: Bytes32


class ConfirmationView(BaseModel):
    status: Literal["pending", "confirmed"]
    agreement: AgreementView
