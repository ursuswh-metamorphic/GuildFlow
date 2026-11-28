import hashlib
import hmac
import re

from eth_account import Account
from eth_account.messages import encode_defunct, encode_typed_data
from eth_hash.auto import keccak
from eth_keys.constants import SECPK1_N
from eth_utils import is_address, is_checksum_address


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normalize_address(value: str) -> str:
    if not isinstance(value, str) or not is_address(value) or int(value, 16) == 0:
        raise ValueError("A nonzero Ethereum address is required")
    body = value[2:]
    if body != body.lower() and body != body.upper() and not is_checksum_address(value):
        raise ValueError("Invalid address checksum")
    return value.lower()


def signature_bytes(value: str) -> bytes:
    if not isinstance(value, str) or not re.fullmatch(r"0x[0-9a-fA-F]{130}", value):
        raise ValueError("Expected a 65-byte EOA signature")
    raw = bytes.fromhex(value[2:])
    r, s, v = int.from_bytes(raw[:32]), int.from_bytes(raw[32:64]), raw[64]
    if not (0 < r < SECPK1_N and 0 < s <= SECPK1_N // 2 and v in {27, 28}):
        raise ValueError("Invalid or noncanonical EOA signature")
    return raw


def recover_personal(message: str, signature: str) -> str:
    return Account.recover_message(
        encode_defunct(text=message), signature=signature_bytes(signature)
    ).lower()


def recover_typed(payload: dict, signature: str) -> str:
    return Account.recover_message(
        encode_typed_data(full_message=payload), signature=signature_bytes(signature)
    ).lower()


def typed_digest(payload: dict) -> str:
    message = encode_typed_data(full_message=payload)
    return "0x" + keccak(b"\x19" + message.version + message.header + message.body).hex()


def csrf_token(session_token: str, origin: str) -> str:
    return hmac.new(
        session_token.encode(), ("GuildFlow CSRF\0" + origin).encode(), hashlib.sha256
    ).hexdigest()
