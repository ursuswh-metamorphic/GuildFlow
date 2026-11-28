import json
from pathlib import Path

import pytest
from eth_keys.constants import SECPK1_N

from app.auth.crypto import signature_bytes


@pytest.mark.parametrize("attack", ["high_s", "zero_r", "zero_s", "bad_v", "short", "nonhex"])
def test_signature_encoding_is_low_s_and_canonical(attack):
    f = json.loads(
        (Path(__file__).parents[2] / "packages/shared/fixtures/agreement-v1.json").read_text(
            encoding="utf-8"
        )
    )
    raw = bytearray(bytes.fromhex(f["orderedSignatures"][0][2:]))
    if attack == "high_s":
        raw[32:64] = (SECPK1_N - int.from_bytes(raw[32:64], "big")).to_bytes(32, "big")
        raw[64] = 27 if raw[64] == 28 else 28
    elif attack == "zero_r":
        raw[:32] = bytes(32)
    elif attack == "zero_s":
        raw[32:64] = bytes(32)
    elif attack == "bad_v":
        raw[64] = 0
    elif attack == "short":
        raw = raw[:64]
    signature = "0x" + raw.hex() if attack != "nonhex" else "0x" + "zz" * 65
    with pytest.raises(ValueError):
        signature_bytes(signature)
