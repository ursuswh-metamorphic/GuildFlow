"""Authenticated encrypted private snapshots. Keys come only from operator secret configuration."""

import base64
import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.core.errors import APIError


def cipher(settings):
    if not settings.evidence_encryption_key:
        raise APIError(
            503, "PRIVATE_STORAGE_NOT_CONFIGURED", "Configure private evidence encryption first."
        )
    return AESGCM(
        base64.b64decode(settings.evidence_encryption_key.get_secret_value(), validate=True)
    )


def encrypt(settings, raw: bytes, scope: str) -> bytes:
    nonce = os.urandom(12)
    return nonce + cipher(settings).encrypt(nonce, raw, ("GuildFlow/v1/" + scope).encode())


def decrypt(settings, data: bytes, scope: str) -> bytes:
    try:
        return cipher(settings).decrypt(data[:12], data[12:], ("GuildFlow/v1/" + scope).encode())
    except (InvalidTag, ValueError):
        raise APIError(
            503, "PRIVATE_SNAPSHOT_UNAVAILABLE", "The private snapshot could not be verified."
        ) from None
