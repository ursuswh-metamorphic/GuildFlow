"""Disabled product boundary: read canonical eligibility, validate, simulate; never sign/send."""

import json
import time
from typing import Literal
from uuid import UUID

from eth_account import Account
from eth_hash.auto import keccak
from pydantic import Field, field_validator
from sqlalchemy import select

from app.api.schemas import ApiUUID, Input, Signature
from app.core.errors import APIError, conflict, missing
from app.intelligence.claims import recommend_claims
from app.intelligence.graph import digest
from app.intelligence.models import AnalysisJob
from app.intelligence.service import assert_current
from app.projects.access import project_access, require_wallet
from app.projects.models import ProjectParty
from app.protocol.schemas import Address, Bytes32
from app.settlement.executor import Denied, Executor, Mandate, selector
from app.settlement.models import ExecutionReview


class SignedMandate(Input):
    document: Mandate
    signature: Signature

    @field_validator("document", mode="before")
    @classmethod
    def json_document(cls, value):
        return Mandate.model_validate_json(json.dumps(value)) if isinstance(value, dict) else value


class ExecutionReviewCreate(Input):
    milestoneId: Bytes32
    payee: Address
    sourceAnalysisId: ApiUUID | None = None
    mandate: SignedMandate | None = None


class ExecutionReviewView(Input):
    id: UUID
    projectId: UUID
    createdBy: UUID
    state: Literal["AWAITING_AUTHORIZATION", "SIMULATED", "REVOKED"]
    observations: list[dict]
    canonical: dict
    mandate: dict | None
    createdAt: str
    executionEnabled: Literal[False] = False
    transactionIntent: dict | None = None
    requiredApproval: str
    applicationLimits: list[str] = Field(default_factory=list)


def view(row):
    return ExecutionReviewView(
        id=row.id,
        projectId=row.project_id,
        createdBy=row.created_by,
        createdAt=row.created_at.isoformat(),
        **row.report,
    )


def validate_mandate(signed, project, item, identity, db, rpc):
    mandate = signed.document
    try:
        signer = Account.recover_message(mandate.message(), signature=signed.signature).lower()
    except Exception:
        raise APIError(
            422, "INVALID_MANDATE_SIGNATURE", "Review a valid principal-signed mandate."
        ) from None
    client = db.scalar(
        select(ProjectParty).where(
            ProjectParty.project_id == project.id, ProjectParty.role == "CLIENT"
        )
    )
    if not client or signer != client.wallet_address or signer != mandate.principal:
        raise conflict("Only the fixed project client can authorize this mandate.")
    require_wallet(db, client.user_id, project.chain_id, signer)
    if (
        project.chain_id != 31337
        or mandate.projectId != project.chain_project_id
        or mandate.registry != project.registry_address
        or mandate.escrow != project.escrow_address
        or mandate.evidence != project.evidence_address
        or mandate.token != project.token_address
        or mandate.milestoneId != item["milestoneId"]
        or mandate.payee != item["payee"]
        or str(mandate.agreementVersion) != item["agreementVersion"]
        or mandate.client != item["client"]
        or mandate.amount != int(item["payeeUnits"]) + int(item["refundUnits"])
        or mandate.award != int(item["payeeUnits"])
    ):
        raise conflict("Mandate scope differs from the exact canonical local claim.")
    if not mandate.issuedAt <= int(time.time()) < mandate.expiresAt:
        raise conflict("The mandate is not currently valid.")
    executor = Executor(None, rpc.rpc)
    snapshot = executor.snapshot(mandate)
    gas_price = int(rpc.rpc("eth_gasPrice", []), 16)
    if gas_price > mandate.maxGasPrice or gas_price * mandate.maxGas > mandate.cumulativeFeeBudget:
        raise conflict("Current fees exceed the reviewed mandate.")
    from eth_abi import encode

    transaction = {
        "from": mandate.executor,
        "to": mandate.escrow,
        "value": "0x0",
        "data": selector("claim(bytes32,bytes32,address)")
        + encode(
            ["bytes32", "bytes32", "address"],
            [
                bytes.fromhex(mandate.projectId[2:]),
                bytes.fromhex(mandate.milestoneId[2:]),
                mandate.payee,
            ],
        ).hex(),
    }
    rpc.rpc("eth_call", [transaction, snapshot["block"]])
    estimated = int(rpc.rpc("eth_estimateGas", [transaction]), 16)
    if estimated > mandate.maxGas:
        raise conflict("Simulation exceeds the authorized gas bound.")
    return {
        "mandateId": str(mandate.mandateId),
        "principal": mandate.principal,
        "executor": mandate.executor,
        "action": "CLAIM",
        "chainId": 31337,
        "projectId": mandate.projectId,
        "milestoneId": mandate.milestoneId,
        "payee": mandate.payee,
        "client": mandate.client,
        "amountCap": str(mandate.maxSettlement),
        "feeCap": str(mandate.cumulativeFeeBudget),
        "expiresAt": mandate.expiresAt,
        "documentHash": "0x" + keccak(mandate.message().body).hex(),
        "authorizationRemaining": "NOT_RESERVED_BY_THIS_REVIEW",
        "journalVerified": False,
        "estimatedFee": str(estimated * gas_price),
    }, transaction


def prepare_review(db, project_id, identity, rpc, payload, key):
    project = project_access(db, project_id, identity, lock=True)
    if project.status == "ARCHIVED":
        raise conflict("The project is archived.")
    request_hash = digest(payload.model_dump(mode="json"))
    prior = db.scalar(
        select(ExecutionReview).where(
            ExecutionReview.project_id == project_id,
            ExecutionReview.created_by == identity.user.id,
            ExecutionReview.request_key == str(key),
        )
    )
    if prior:
        if prior.request_hash != request_hash:
            raise conflict("Idempotency key belongs to another execution review.")
        return view(prior)
    if payload.sourceAnalysisId:
        analysis = db.get(AnalysisJob, payload.sourceAnalysisId)
        if not analysis or analysis.project_id != project_id:
            raise missing()
        if analysis.status != "SUCCEEDED":
            raise conflict("The advisory analysis is incomplete.")
        assert_current(db, analysis, rpc, identity)
    canonical = recommend_claims(rpc, project)
    item = next(
        (
            i
            for i in canonical["items"]
            if i["milestoneId"] == payload.milestoneId and i["payee"] == payload.payee
        ),
        None,
    )
    if item is None:
        raise conflict("No current canonical eligible claim matches this recommendation.")
    observations = [
        {"state": "RECOMMENDED"},
        {"state": "CANONICALLY_ELIGIBLE", "blockHash": canonical["blockHash"]},
    ]
    mandate, transaction, state = None, None, "AWAITING_AUTHORIZATION"
    if payload.mandate:
        try:
            mandate, transaction = validate_mandate(
                payload.mandate, project, item, identity, db, rpc
            )
        except Denied:
            raise conflict("Local executor policy or simulation could not be verified.") from None
        state = "SIMULATED"
        observations.extend([{"state": "MANDATE_VALIDATED"}, {"state": "SIMULATED"}])
    report = {
        "state": state,
        "observations": observations,
        "canonical": {**canonical, "items": [item]},
        "mandate": mandate,
        "transactionIntent": transaction,
        "requiredApproval": "SEPARATE_FRESH_EXECUTOR_AUTHORIZATION_AND_DURABLE_JOURNAL",
        "applicationLimits": [
            "PRODUCT_SIGNING_DISABLED",
            "NO_RESERVATION_OR_BROADCAST",
            "SIMULATION_IS_NOT_PAYMENT",
            "JOURNAL_REVOCATION_NOT_CHECKED",
        ],
    }
    row = ExecutionReview(
        project_id=project_id,
        created_by=identity.user.id,
        request_key=str(key),
        request_hash=request_hash,
        report=report,
    )
    db.add(row)
    db.flush()
    return view(row)
