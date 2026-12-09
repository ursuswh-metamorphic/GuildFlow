"""Deterministic read-only eligibility; never constructs calldata or signs."""

from app.core.errors import APIError
from app.settlement.chain import settlement_snapshot


def eligible_claims(snapshot, timestamp):
    items = []
    for milestone in snapshot["milestones"]:
        for tranche in milestone["tranches"]:
            state = tranche["state"]
            if state != "RESOLVED" and not (
                state == "ACCEPTED"
                and timestamp >= int(tranche["acceptedAt"]) + int(milestone["challengeSeconds"])
            ):
                continue
            amount = int(tranche["amount"])
            award = int(tranche["awardPayee"]) if state == "RESOLVED" else amount
            if not 0 <= award <= amount:
                raise APIError(503, "INVALID_CLAIM_STATE", "Claim bounds could not be verified.")
            items.append(
                {
                    "milestoneId": milestone["milestoneId"],
                    "payee": tranche["payee"],
                    "payeeUnits": str(award),
                    "refundUnits": str(amount - award),
                    "client": milestone["client"],
                    "state": state,
                }
            )
    return items


def recommend_claims(rpc, project):
    snapshot = settlement_snapshot(rpc, project)
    block = rpc.rpc("eth_getBlockByNumber", [hex(snapshot["confirmedBlock"]), False])
    if not block or block["hash"] != snapshot["blockHash"]:
        raise APIError(503, "CHAIN_CHANGED", "Canonical claim state changed; retry later.")
    return {
        "confirmedBlock": snapshot["confirmedBlock"],
        "blockHash": snapshot["blockHash"],
        "chainId": snapshot["chainId"],
        "items": eligible_claims(snapshot, int(block["timestamp"], 16)),
        "advisoryOnly": True,
        "executionAuthorized": False,
    }
