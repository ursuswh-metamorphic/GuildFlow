"""Strict decoder driven by Solidity-generated event ABI, including indexed fields."""

import json
from pathlib import Path

from eth_abi import decode, encode
from eth_hash.auto import keccak

from app.core.errors import APIError

ABI = json.loads(Path(__file__).with_name("events.json").read_text(encoding="utf-8"))
EVENTS = {}
for contract, events in ABI.items():
    for event in events:
        signature = event["name"] + "(" + ",".join(p["type"] for p in event["inputs"]) + ")"
        EVENTS["0x" + keccak(signature.encode()).hex()] = (contract, event)


def decode_event(project, log):
    try:
        contract, event = EVENTS[log["topics"][0]]
        address = {
            "AgreementRegistry": project.registry_address,
            "EvidenceRegistry": project.evidence_address,
            "MilestoneEscrow": project.escrow_address,
        }[contract]
        indexed = [p for p in event["inputs"] if p["indexed"]]
        plain = [p for p in event["inputs"] if not p["indexed"]]
        if (
            log["address"].lower() != address
            or log.get("removed", False)
            or len(log["topics"]) != len(indexed) + 1
            or log["topics"][1] != project.chain_project_id
        ):
            raise ValueError("event scope")
        values = {}
        for field, topic in zip(indexed, log["topics"][1:], strict=True):
            raw = bytes.fromhex(topic[2:])
            if len(raw) != 32:
                raise ValueError("topic size")
            values[field["name"]] = decode([field["type"]], raw)[0]
        raw = bytes.fromhex(log["data"][2:])
        types = [p["type"] for p in plain]
        data = decode(types, raw)
        if encode(types, data) != raw:
            raise ValueError("noncanonical event data")
        values.update({p["name"]: v for p, v in zip(plain, data, strict=True)})
        return event["name"], {
            k: "0x" + v.hex() if isinstance(v, bytes) else v.lower() if isinstance(v, str) else v
            for k, v in values.items()
        }
    except (ValueError, KeyError, TypeError, IndexError, OverflowError) as error:
        raise APIError(
            503, "INVALID_INDEXED_EVENT", "A scoped chain event failed verification."
        ) from error
