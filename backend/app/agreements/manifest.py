from typing import Annotated, Literal

from eth_abi import encode
from eth_hash.auto import keccak
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.protocol.hashing import canonical_bytes
from app.protocol.schemas import Address, Bytes32

ZERO = "0x" + "00" * 32
UInt = Annotated[str, StringConstraints(strict=True, pattern=r"^(0|[1-9][0-9]{0,77})$")]
TERMS_TYPES = [
    "bytes32",
    "uint256",
    "bytes32",
    "address",
    "uint256",
    "uint64",
    "uint32",
    "uint32",
    "uint32",
    "address[]",
    "uint256[]",
    "uint16[]",
]
AGREEMENT_FIELDS = [
    {"name": "projectId", "type": "bytes32"},
    {"name": "version", "type": "uint256"},
    {"name": "prevHash", "type": "bytes32"},
    {"name": "manifestHash", "type": "bytes32"},
    {"name": "termsRoot", "type": "bytes32"},
    {"name": "partiesHash", "type": "bytes32"},
    {"name": "signDeadline", "type": "uint256"},
]


def integer(value: str, bits: int = 256, positive: bool = False) -> int:
    number = int(value)
    if not (int(positive) <= number < 2**bits):
        raise ValueError(f"Integer must fit uint{bits}")
    return number


def project_identifier(client: str, nonce: bytes) -> str:
    if len(nonce) != 12:
        raise ValueError("Project nonce must contain 12 bytes")
    return client + nonce.hex()


class ProtocolModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Allocation(ProtocolModel):
    payee: Address
    amount: UInt
    fallbackPayeeBps: UInt

    @model_validator(mode="after")
    def valid(self) -> "Allocation":
        integer(self.amount, positive=True)
        if int(self.fallbackPayeeBps) > 10000:
            raise ValueError("Fallback must be within 0..10000 basis points")
        return self


class Milestone(ProtocolModel):
    milestoneId: Bytes32
    title: str = Field(min_length=1, max_length=160)
    scope: str = Field(min_length=1, max_length=32000)
    acceptanceCriteria: str = Field(min_length=1, max_length=32000)
    token: Address
    budget: UInt
    submissionDeadline: UInt
    reviewSeconds: UInt
    challengeSeconds: UInt
    resolutionSeconds: UInt
    allocations: list[Allocation] = Field(min_length=1, max_length=5)

    @model_validator(mode="after")
    def valid(self) -> "Milestone":
        if self.milestoneId == ZERO or int(self.token, 16) == 0:
            raise ValueError("Milestone and token must be nonzero")
        integer(self.budget, positive=True)
        integer(self.submissionDeadline, 64, positive=True)
        for value, maximum in [
            (self.reviewSeconds, 30 * 86400),
            (self.challengeSeconds, 30 * 86400),
            (self.resolutionSeconds, 90 * 86400),
        ]:
            if not (1 <= integer(value, 32) <= maximum):
                raise ValueError("Duration exceeds signed protocol bounds")
        payees = [a.payee for a in self.allocations]
        if payees != sorted(set(payees)):
            raise ValueError("Allocations must be sorted and unique")
        if sum(int(a.amount) for a in self.allocations) != int(self.budget):
            raise ValueError("Allocations must exactly sum to budget")
        return self


class AgreementManifest(ProtocolModel):
    schemaVersion: Literal["1"] = "1"
    chainId: UInt
    registry: Address
    escrow: Address
    projectId: Bytes32
    version: UInt
    prevHash: Bytes32
    client: Address
    contributors: list[Address] = Field(min_length=2, max_length=5)
    resolver: Address
    title: str = Field(min_length=1, max_length=160)
    scope: str = Field(min_length=1, max_length=32000)
    acceptanceCriteria: str = Field(min_length=1, max_length=32000)
    signDeadline: UInt
    milestones: list[Milestone] = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def valid(self) -> "AgreementManifest":
        for value in [self.chainId, self.version, self.signDeadline]:
            integer(value, positive=True)
        parties = [self.client, *self.contributors, self.resolver]
        if len(set(parties)) != len(parties) or any(int(a, 16) == 0 for a in parties):
            raise ValueError("Project parties must be distinct and nonzero")
        if self.contributors != sorted(self.contributors):
            raise ValueError("Contributors must be sorted")
        if self.projectId[:42] != self.client:
            raise ValueError("Project ID must belong to the client namespace")
        if int(self.registry, 16) == 0 or int(self.escrow, 16) == 0:
            raise ValueError("Deployment addresses must be nonzero")
        if (int(self.version) == 1) != (self.prevHash == ZERO):
            raise ValueError("Only the first version uses a zero previous manifest hash")
        ids = [m.milestoneId for m in self.milestones]
        if ids != sorted(set(ids)):
            raise ValueError("Milestones must be sorted and unique")
        for milestone in self.milestones:
            if any(a.payee not in self.contributors for a in milestone.allocations):
                raise ValueError("Every allocation must belong to a contributor")
        if len(canonical_bytes(self.model_dump())) > 262144:
            raise ValueError("Manifest exceeds the API resource quota")
        return self


def commitments(manifest: AgreementManifest) -> dict:
    payload = manifest.model_dump()
    canonical = canonical_bytes(payload).decode("utf-8")
    manifest_hash = "0x" + keccak(canonical.encode()).hex()
    parties_hash = (
        "0x"
        + keccak(
            encode(
                ["address", "address[]", "address"],
                [manifest.client, manifest.contributors, manifest.resolver],
            )
        ).hex()
    )
    terms = []
    for milestone in manifest.milestones:
        values = [
            bytes.fromhex(manifest.projectId[2:]),
            int(manifest.version),
            bytes.fromhex(milestone.milestoneId[2:]),
            milestone.token,
            int(milestone.budget),
            int(milestone.submissionDeadline),
            int(milestone.reviewSeconds),
            int(milestone.challengeSeconds),
            int(milestone.resolutionSeconds),
            [a.payee for a in milestone.allocations],
            [int(a.amount) for a in milestone.allocations],
            [int(a.fallbackPayeeBps) for a in milestone.allocations],
        ]
        leaf = keccak(keccak(encode(TERMS_TYPES, values)))
        # JSON values remain protocol strings, independent of Python numeric/bytes representation.
        wire = [
            manifest.projectId,
            manifest.version,
            milestone.milestoneId,
            milestone.token,
            milestone.budget,
            milestone.submissionDeadline,
            milestone.reviewSeconds,
            milestone.challengeSeconds,
            milestone.resolutionSeconds,
            [a.payee for a in milestone.allocations],
            [a.amount for a in milestone.allocations],
            [a.fallbackPayeeBps for a in milestone.allocations],
        ]
        terms.append(
            {
                "milestoneId": milestone.milestoneId,
                "leaf": "0x" + leaf.hex(),
                "values": wire,
                "proof": [],
                "_leaf": leaf,
            }
        )
    # OZ complete binary tree: sorted leaves placed from the last node backwards, no padding.
    # Reference: OpenZeppelin merkle-tree core.ts makeMerkleTree; cross-language fixtures test it.
    order = sorted(range(len(terms)), key=lambda i: terms[i]["_leaf"])
    tree = [b""] * (2 * len(terms) - 1)
    positions = {}
    for rank, index in enumerate(order):
        position = len(tree) - 1 - rank
        tree[position] = terms[index]["_leaf"]
        positions[index] = position
    for i in range(len(tree) - 1 - len(terms), -1, -1):
        pair = sorted([tree[2 * i + 1], tree[2 * i + 2]])
        tree[i] = keccak(pair[0] + pair[1])
    for index, term in enumerate(terms):
        position = positions[index]
        while position:
            sibling = position - 1 if position % 2 == 0 else position + 1
            term["proof"].append("0x" + tree[sibling].hex())
            position = (position - 1) // 2
        del term["_leaf"]
    root = "0x" + tree[0].hex()
    typed = {
        "domain": {
            "name": "GuildFlow Agreement",
            "version": "1",
            "chainId": int(manifest.chainId),
            "verifyingContract": manifest.registry,
        },
        "types": {"Agreement": AGREEMENT_FIELDS},
        "primaryType": "Agreement",
        "message": {
            "projectId": manifest.projectId,
            "version": manifest.version,
            "prevHash": manifest.prevHash,
            "manifestHash": manifest_hash,
            "termsRoot": root,
            "partiesHash": parties_hash,
            "signDeadline": manifest.signDeadline,
        },
    }
    return {
        "canonical": canonical,
        "manifestHash": manifest_hash,
        "termsRoot": root,
        "partiesHash": parties_hash,
        "typedData": typed,
        "terms": terms,
    }
