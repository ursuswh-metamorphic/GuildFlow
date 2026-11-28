"""RFC 8785 bytes and OZ StandardMerkleTree-compatible sorted-pair verification."""

from typing import Any

import rfc8785
from eth_hash.auto import keccak


def canonical_bytes(value: Any) -> bytes:
    def check(item: Any) -> None:
        if isinstance(item, (int, float)) and not isinstance(item, bool):
            raise ValueError("Protocol amounts, versions and times must be decimal strings")
        if isinstance(item, dict):
            for child in item.values():
                check(child)
        elif isinstance(item, list):
            for child in item:
                check(child)

    check(value)
    return rfc8785.dumps(value)


def record_hash(value: Any) -> bytes:
    return keccak(canonical_bytes(value))


def evidence_leaf(digest: bytes) -> bytes:
    if len(digest) != 32:
        raise ValueError("recordHash must be bytes32")
    return keccak(keccak(digest))


def verify_proof(leaf: bytes, proof: list[bytes], root: bytes) -> bool:
    if len(leaf) != 32 or len(root) != 32 or any(len(p) != 32 for p in proof):
        return False
    result = leaf
    for sibling in proof:
        result = keccak(min(result, sibling) + max(result, sibling))
    return result == root
