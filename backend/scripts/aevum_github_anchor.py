"""One scoped testnet evidence anchor; reuses the tested journal-before-send operator.

Default mode cannot unlock or broadcast. Owner console mode unlocks only the existing
lead keystore, never regenerates wallets, transfers tokens or redeploys contracts.
"""

import argparse
import getpass
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

from eth_abi import encode
from eth_hash.auto import keccak

from app.agreements.chain import selector
from scripts import aevum_operator as operator
from scripts.aevum_operator import ROOT, Run, UnlockMismatch, atomic_json, require, unlock_keyfile

ROLE = "contributor-1-lead"
REGISTRY = "0xd8785373b0176ba990e19f8b4e0e3d29e5b9a5a8"
FEE_CAP = 1_000_000_000_000_000  # 0.001 tQDAY, no token transfer.


def validate_vault():
    # Only this non-secret ACL/help check is captured. The parent process keeps
    # its own console for getpass; the child must never open an interactive host.
    result = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-File",
            str(ROOT / "scripts/new-aevum-wallets.ps1"),
            "-ValidateOnly",
        ],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    require(result.returncode == 0, "KEYSTORE_ACL_VALIDATOR_FAILED")
    require(
        "Verified NTFS, protected ACL, current user and SYSTEM only." in result.stdout
        and "Native Foundry argument forwarding verified without unlocking a key." in result.stdout,
        "KEYSTORE_VALIDATION_INCOMPLETE",
    )


def request_for(checkpoint, live, deployment):
    require(checkpoint.get("sourceVerified") is True, "SOURCE_VERIFICATION_REQUIRED")
    require(checkpoint.get("snapshotHashVerified") is True, "SNAPSHOT_VERIFICATION_REQUIRED")
    require(checkpoint.get("independentMerkleProofVerified") is True, "PROOF_VERIFICATION_REQUIRED")
    require(checkpoint["projectId"] == live["projectId"], "PROJECT_MISMATCH")
    require(deployment["chainId"] == 44005, "WRONG_CHAIN")
    require(deployment["address"] == REGISTRY, "UNEXPECTED_REGISTRY")
    require(
        checkpoint["milestoneId"]
        == "0x" + keccak(b"GuildFlow live GitHub prospective evidence milestone v1").hex(),
        "MILESTONE_MISMATCH",
    )
    root = checkpoint["root"]
    require(
        isinstance(root, str) and root.startswith("0x") and len(root) == 66 and int(root, 16) > 0,
        "INVALID_ROOT",
    )
    contributor = live["wallets"][ROLE]
    args = [
        bytes.fromhex(live["chainProjectId"][2:]),
        bytes.fromhex(checkpoint["milestoneId"][2:]),
        contributor,
        bytes.fromhex(root[2:]),
    ]
    data = (
        selector("anchor(bytes32,bytes32,address,bytes32)")
        + encode(["bytes32", "bytes32", "address", "bytes32"], args).hex()
    )
    return {"to": REGISTRY, "data": data, "from": contributor, "value": "0x0"}, args


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dependencies", required=True)
    parser.add_argument("--broadcast-authorized-testnet", action="store_true")
    options = parser.parse_args()
    checkpoint = json.loads((ROOT / "docs/testing/live-github-acceptance.json").read_text())
    live = json.loads((ROOT / "docs/testing/aevum-live.json").read_text())
    deployment = json.loads((ROOT / "deployments/aevum/evidence.json").read_text())
    tx, args = request_for(checkpoint, live, deployment)
    run = Run(SimpleNamespace(local=False, dependencies=options.dependencies))
    if options.broadcast_authorized_testnet:
        require(sys.stdin.isatty(), "OWNER_INTERACTIVE_CONSOLE_REQUIRED")
        require(not run.git("status", "--porcelain").strip(), "CLEAN_COMMITTED_SOURCE_REQUIRED")
    # Run initialization reads the old journal but does not write it. Every subsequent
    # save is redirected to this separate single-purpose journal before any signing.
    run.output = ROOT / "docs/testing/github-aevum-anchor.json"
    scope = {"batchId": checkpoint["batchId"], "to": tx["to"], "data": tx["data"]}
    run.report = (
        json.loads(run.output.read_text())
        if run.output.exists()
        else {
            "kind": "SCOPED_GITHUB_AEVUM_ANCHOR",
            "chainId": 44005,
            "scope": scope,
            "transactions": {},
            "steps": {},
            "feeCapUnits": str(FEE_CAP),
        }
    )
    require(
        run.report["chainId"] == 44005 and run.report["scope"] == scope, "JOURNAL_SCOPE_CHANGED"
    )
    code = run.rpc("eth_getCode", [REGISTRY, "latest"])
    require("0x" + keccak(bytes.fromhex(code[2:])).hex() == deployment["codeHash"], "CODE_CHANGED")
    registry = run.call(REGISTRY, "agreementRegistry()", outputs=["address"])[0]
    require(
        registry.lower() == deployment["constructorArgs"][0].lower(), "REGISTRY_BINDING_CHANGED"
    )
    anchored = run.call(
        REGISTRY,
        "isAnchored(bytes32,bytes32,address,bytes32)",
        ["bytes32", "bytes32", "address", "bytes32"],
        args,
        ["bool"],
    )[0]
    require(
        not anchored or bool(run.report["transactions"]), "ALREADY_ANCHORED_FIND_ORIGINAL_RECEIPT"
    )
    gas = (int(run.rpc("eth_estimateGas", [tx]), 16) * 12 + 9) // 10
    price = int(run.rpc("eth_gasPrice", []), 16)
    balance = int(run.rpc("eth_getBalance", [tx["from"], "pending"]), 16)
    require(0 < price <= 5_000_000_000 and gas * price <= FEE_CAP, "FEE_CAP_EXCEEDED")
    require(balance >= gas * price, "INSUFFICIENT_GAS")
    preflight = {
        "chainId": 44005,
        "batchId": checkpoint["batchId"],
        "transaction": tx,
        "bufferedGasLimit": str(gas),
        "gasPriceUnits": str(price),
        "maximumEstimatedFeeUnits": str(gas * price),
        "feeCapUnits": str(FEE_CAP),
        "signerBalanceUnits": str(balance),
        "alreadyAnchored": anchored,
        "transactionsSent": 0,
    }
    atomic_json(ROOT / "docs/testing/github-anchor-preflight.json", preflight)
    if not options.broadcast_authorized_testnet:
        print(json.dumps(preflight))
        return
    print("Checking existing encrypted-keystore ACLs (non-interactive child).", flush=True)
    validate_vault()
    print(
        "ACL/Foundry validation returned. Opening hidden password prompt in this console.",
        flush=True,
    )
    run.addresses = {ROLE: tx["from"]}
    vault = Path(os.environ["LOCALAPPDATA"]) / "GuildFlow/keystores/aevum" / ROLE
    try:
        for attempt in range(3):
            password = getpass.getpass("Existing lead keystore encryption password (hidden): ")
            try:
                run.accounts[ROLE] = unlock_keyfile(vault, tx["from"], password)
                break
            except UnlockMismatch:
                print("Password mismatch; keystore unchanged.")
                require(attempt < 2, "PASSWORD_MISMATCH")
            finally:
                del password
        # The reused sender rechecks chain, simulation, nonce and balance, saves the
        # signed transaction hash before submission and resumes only the same hash.
        operator.FEE_CAP = FEE_CAP
        run.send("GITHUB_SOURCE_ANCHOR", ROLE, to=REGISTRY, data=tx["data"], value=0)
        run.save("CONFIRMED")
    finally:
        run.accounts.clear()
        run.http.close()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        code = str(error)
        if not re.fullmatch(r"[A-Z0-9_]{1,100}", code):
            code = type(error).__name__
        print("Stopped safely: " + code)
        raise SystemExit(1) from None
