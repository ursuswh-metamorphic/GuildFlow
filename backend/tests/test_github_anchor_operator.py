import copy
import json
import subprocess
from types import SimpleNamespace

import pytest

from scripts.aevum_github_anchor import ROOT, request_for, validate_vault


def inputs():
    return [
        json.loads((ROOT / path).read_text())
        for path in [
            "docs/testing/live-github-acceptance.json",
            "docs/testing/aevum-live.json",
            "deployments/aevum/evidence.json",
        ]
    ]


def test_scope_encodes_zero_value_anchor_for_fixed_lead_only():
    checkpoint, live, deployment = inputs()
    tx, args = request_for(checkpoint, live, deployment)
    assert tx["value"] == "0x0"
    assert tx["from"] == live["wallets"]["contributor-1-lead"]
    assert tx["to"] == deployment["address"]
    assert len(bytes.fromhex(tx["data"][2:])) == 4 + 4 * 32
    assert args[0].hex() == live["chainProjectId"][2:]
    assert args[3].hex() == checkpoint["root"][2:]


@pytest.mark.parametrize(
    "field,value",
    [
        ("sourceVerified", False),
        ("snapshotHashVerified", False),
        ("independentMerkleProofVerified", False),
        ("projectId", "00000000-0000-4000-8000-000000000001"),
        ("milestoneId", "0x" + "00" * 32),
        ("root", "0x" + "00" * 32),
    ],
)
def test_unverified_or_changed_scope_rejected(field, value):
    checkpoint, live, deployment = copy.deepcopy(inputs())
    checkpoint[field] = value
    with pytest.raises(RuntimeError):
        request_for(checkpoint, live, deployment)


@pytest.mark.parametrize("field,value", [("chainId", 1), ("address", "0x" + "11" * 20)])
def test_foreign_deployment_rejected(field, value):
    checkpoint, live, deployment = inputs()
    deployment[field] = value
    with pytest.raises(RuntimeError):
        request_for(checkpoint, live, deployment)


def test_acl_child_is_noninteractive_and_cannot_read_parent_password(monkeypatch):
    def child(args, **kwargs):
        assert "-NonInteractive" in args and "-ValidateOnly" in args
        assert kwargs["stdin"] == subprocess.DEVNULL
        assert kwargs["capture_output"] is True
        assert kwargs["timeout"] == 60
        return SimpleNamespace(
            returncode=0,
            stdout="Verified NTFS, protected ACL, current user and SYSTEM only.\n"
            "Native Foundry argument forwarding verified without unlocking a key.",
        )

    monkeypatch.setattr("scripts.aevum_github_anchor.subprocess.run", child)
    validate_vault()


@pytest.mark.parametrize("code,output", [(1, ""), (0, "partial output")])
def test_acl_failure_or_incomplete_output_stops_before_unlock(monkeypatch, code, output):
    monkeypatch.setattr(
        "scripts.aevum_github_anchor.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(returncode=code, stdout=output),
    )
    with pytest.raises(RuntimeError, match="KEYSTORE_"):
        validate_vault()
