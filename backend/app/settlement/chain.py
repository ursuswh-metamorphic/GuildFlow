"""Read-only contract adapter. Every snapshot is pinned to one verified block."""

from eth_abi import decode, encode
from eth_hash.auto import keccak

from app.agreements.chain import selector, verified_response
from app.core.errors import APIError, conflict

MILESTONE_TYPE = (
    "(bool,uint256,bytes32,uint256,uint64,uint32,uint32,uint32,"
    "address,address,address[],uint256,uint256,uint256)"
)
TRANCHE_TYPE = (
    "(uint256,uint16,uint8,bytes32,uint256,uint256,uint256,"
    "uint256,bytes32,bytes32,bool,uint256,uint256)"
)
TERMS_TYPE = (
    "(bytes32,uint256,bytes32,address,uint256,uint64,uint32,"
    "uint32,uint32,address[],uint256[],uint16[])"
)
STATES = ["NONE", "FUNDED", "SUBMITTED", "ACCEPTED", "DISPUTED", "RESOLVED", "SETTLED", "REFUNDED"]


def identifier(value):
    return bytes.fromhex(value[2:])


@verified_response
def deployment(rpc, project, tag):
    rpc._contract(project, tag)
    for address, expected in [
        (project.escrow_address, project.escrow_code_hash),
        (project.evidence_address, project.evidence_code_hash),
    ]:
        if not address or not expected:
            raise APIError(
                503, "SETTLEMENT_NOT_CONFIGURED", "Verified settlement deployments are required."
            )
        code = rpc.rpc("eth_getCode", [address, tag])
        if not code or code == "0x" or "0x" + keccak(identifier(code)).hex() != expected:
            raise APIError(
                503, "SETTLEMENT_CODE_MISMATCH", "Settlement code identity could not be verified."
            )
    for method, expected in [
        ("token()", project.token_address),
        ("agreementRegistry()", project.registry_address),
        ("evidenceRegistry()", project.evidence_address),
    ]:
        if (
            rpc.call(project.escrow_address, method, [], [], ["address"], tag)[0].lower()
            != expected
        ):
            raise APIError(
                503,
                "SETTLEMENT_BINDING_MISMATCH",
                "Contract dependencies do not match the project.",
            )
    if (
        rpc.call(project.evidence_address, "agreementRegistry()", [], [], ["address"], tag)[
            0
        ].lower()
        != project.registry_address
    ):
        raise APIError(
            503,
            "SETTLEMENT_BINDING_MISMATCH",
            "Evidence registry uses a different agreement registry.",
        )


def scalar(rpc, address, signature, types, values, output="uint256", tag="latest"):
    return rpc.call(address, signature, types, values, [output], tag)[0]


@verified_response
def milestone(rpc, project, milestone_id, tag):
    m = scalar(
        rpc,
        project.escrow_address,
        "getMilestone(bytes32,bytes32)",
        ["bytes32", "bytes32"],
        [identifier(project.chain_project_id), identifier(milestone_id)],
        MILESTONE_TYPE,
        tag,
    )
    if not m[0]:
        return None
    return {
        "milestoneId": milestone_id,
        "version": str(m[1]),
        "termsHash": "0x" + m[2].hex(),
        "budget": str(m[3]),
        "submissionDeadline": str(m[4]),
        "reviewSeconds": str(m[5]),
        "challengeSeconds": str(m[6]),
        "resolutionSeconds": str(m[7]),
        "client": m[8].lower(),
        "resolver": m[9].lower(),
        "payees": [p.lower() for p in m[10]],
        "outstanding": str(m[11]),
        "paid": str(m[12]),
        "refunded": str(m[13]),
    }


@verified_response
def tranche(rpc, project, milestone_id, payee, tag):
    t = scalar(
        rpc,
        project.escrow_address,
        "getTranche(bytes32,bytes32,address)",
        ["bytes32", "bytes32", "address"],
        [identifier(project.chain_project_id), identifier(milestone_id), payee],
        TRANCHE_TYPE,
        tag,
    )
    return {
        "payee": payee,
        "amount": str(t[0]),
        "fallbackPayeeBps": str(t[1]),
        "state": STATES[t[2]],
        "submissionRoot": "0x" + t[3].hex(),
        "submittedAt": str(t[4]),
        "acceptedAt": str(t[5]),
        "disputedAt": str(t[6]),
        "awardPayee": str(t[7]),
        "reasonHash": "0x" + t[8].hex(),
        "decisionHash": "0x" + t[9].hex(),
        "fallbackResolution": t[10],
        "paid": str(t[11]),
        "refunded": str(t[12]),
    }


def funded_at(rpc, project, tag):
    deployment(rpc, project, tag)
    count = scalar(
        rpc,
        project.escrow_address,
        "fundedMilestoneCount(bytes32)",
        ["bytes32"],
        [identifier(project.chain_project_id)],
        tag=tag,
    )
    if count > 100:
        raise APIError(503, "MILESTONE_QUOTA", "Import/reconcile this project before continuing.")
    result = {}
    for index in range(count):
        mid = scalar(
            rpc,
            project.escrow_address,
            "fundedMilestoneAt(bytes32,uint256)",
            ["bytes32", "uint256"],
            [identifier(project.chain_project_id), index],
            "bytes32",
            tag,
        )
        mid = "0x" + mid.hex()
        value = milestone(rpc, project, mid, tag)
        if not value or mid in result:
            raise APIError(
                503, "INVALID_CHAIN_RESPONSE", "Funded milestone identity is inconsistent."
            )
        result[mid] = value
    return result


@verified_response
def funded_snapshot(rpc, project):
    head = rpc.head()
    height = int(head["number"], 16)
    confirmed = max(0, height - rpc.settings.confirmations + 1)
    latest = funded_at(rpc, project, hex(height))
    stable = funded_at(rpc, project, hex(confirmed))

    def identity(rows):
        return {key: (m["version"], m["termsHash"]) for key, m in rows.items()}

    if identity(latest) != identity(stable):
        raise conflict("Funding is awaiting confirmations; retry the amendment after finality.")
    block = rpc.rpc("eth_getBlockByNumber", [hex(confirmed), False])
    return {
        "milestones": stable,
        "blockNumber": confirmed,
        "blockHash": block["hash"],
        "timestamp": int(head["timestamp"], 16),
    }


@verified_response
def settlement_snapshot(rpc, project):
    head = rpc.head()
    height = max(0, int(head["number"], 16) - rpc.settings.confirmations + 1)
    tag = hex(height)
    rows = funded_at(rpc, project, tag)
    for mid, m in rows.items():
        m["tranches"] = [tranche(rpc, project, mid, payee, tag) for payee in m["payees"]]
        if sum(int(t["amount"]) for t in m["tranches"]) != int(m["budget"]):
            raise APIError(
                503, "ACCOUNTING_MISMATCH", "Tranche accounting could not be reconciled."
            )
        if int(m["outstanding"]) + int(m["paid"]) + int(m["refunded"]) != int(m["budget"]):
            raise APIError(
                503, "ACCOUNTING_MISMATCH", "Milestone accounting could not be reconciled."
            )
    held = scalar(
        rpc,
        project.token_address,
        "balanceOf(address)",
        ["address"],
        [project.escrow_address],
        tag=tag,
    )
    outstanding = scalar(rpc, project.escrow_address, "totalOutstanding()", [], [], tag=tag)
    if held < outstanding:
        raise APIError(
            503, "INSOLVENT_ESCROW", "Escrow token balance is below outstanding obligations."
        )
    block = rpc.rpc("eth_getBlockByNumber", [tag, False])
    return {
        "chainId": project.chain_id,
        "escrow": project.escrow_address,
        "token": project.token_address,
        "confirmedBlock": height,
        "blockHash": block["hash"],
        "milestones": list(rows.values()),
        "globalTokenBalance": str(held),
        "globalOutstanding": str(outstanding),
        "summary": {
            key: str(sum(int(m[key]) for m in rows.values()))
            for key in ["budget", "outstanding", "paid", "refunded"]
        },
    }


def calldata(signature, types, values):
    return selector(signature) + encode(types, values).hex()


@verified_response
def receipt(rpc, project, tx_hash, target):
    head = rpc.head()
    deployment(rpc, project, "latest")
    result = rpc.rpc("eth_getTransactionReceipt", [tx_hash])
    if result is None:
        return None
    if result["transactionHash"].lower() != tx_hash or result["to"].lower() != target:
        raise APIError(
            409, "RECEIPT_MISMATCH", "The receipt targets a different transaction/contract."
        )
    if result["status"] != "0x1":
        raise APIError(
            409,
            "TRANSACTION_REVERTED",
            "The transaction reverted; no successful action is confirmed.",
        )
    height = int(result["blockNumber"], 16)
    block = rpc.rpc("eth_getBlockByNumber", [hex(height), False])
    if not block or block["hash"] != result["blockHash"]:
        raise APIError(409, "CHAIN_REORG", "The transaction block is no longer canonical.")
    if int(head["number"], 16) - height + 1 < rpc.settings.confirmations:
        return None
    tx = rpc.rpc("eth_getTransactionByHash", [tx_hash])
    if (
        not tx
        or tx["hash"].lower() != tx_hash
        or tx["to"].lower() != target
        or int(tx["value"], 16) != 0
    ):
        raise APIError(409, "TRANSACTION_MISMATCH", "The actual transaction could not be matched.")
    return {
        "receipt": result,
        "tx": tx,
        "blockNumber": height,
        "blockHash": result["blockHash"],
        "confirmedTag": hex(int(head["number"], 16) - rpc.settings.confirmations + 1),
    }


def matching_log(result, address, signature, topics, data_types):
    expected = ["0x" + keccak(signature.encode()).hex(), *topics]
    for log in result["receipt"].get("logs", []):
        if (
            log.get("address", "").lower() == address
            and log.get("topics") == expected
            and not log.get("removed", False)
        ):
            try:
                return decode(data_types, identifier(log["data"])), log
            except Exception:
                continue
    raise APIError(409, "EVENT_MISMATCH", "The expected scoped contract event is missing.")


def address_topic(address):
    return "0x" + "00" * 12 + address[2:]


@verified_response
def confirm_anchor(rpc, project, batch, tx_hash):
    result = receipt(rpc, project, tx_hash, project.evidence_address)
    if result is None:
        return None
    expected = calldata(
        "anchor(bytes32,bytes32,address,bytes32)",
        ["bytes32", "bytes32", "address", "bytes32"],
        [
            identifier(project.chain_project_id),
            identifier(batch.milestone_id),
            batch.contributor_wallet,
            identifier(batch.root),
        ],
    )
    if result["tx"].get("input", "").lower() != expected:
        raise APIError(
            409, "ANCHOR_CALLDATA_MISMATCH", "The transaction does not anchor this exact batch."
        )
    values, log = matching_log(
        result,
        project.evidence_address,
        "EvidenceAnchored(bytes32,bytes32,address,bytes32,address)",
        [project.chain_project_id, batch.milestone_id, address_topic(batch.contributor_wallet)],
        ["bytes32", "address"],
    )
    if "0x" + values[0].hex() != batch.root or values[1].lower() != result["tx"]["from"].lower():
        raise APIError(
            409, "ANCHOR_EVENT_MISMATCH", "The anchor event does not match this commitment."
        )
    anchored = scalar(
        rpc,
        project.evidence_address,
        "isAnchored(bytes32,bytes32,address,bytes32)",
        ["bytes32", "bytes32", "address", "bytes32"],
        [
            identifier(project.chain_project_id),
            identifier(batch.milestone_id),
            batch.contributor_wallet,
            identifier(batch.root),
        ],
        "bool",
        result["confirmedTag"],
    )
    if not anchored:
        raise APIError(
            409, "ANCHOR_STATE_MISMATCH", "The confirmed registry does not contain this scope/root."
        )
    return {**result, "event": log}
