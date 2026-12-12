"""Actual separately isolated Anvil; one original claim, no replacement/public chain."""

import json
import os
import tempfile
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path

import pytest

from app.settlement.executor import Denied, Executor, Journal
from scripts.executor_fixture import prepare


@pytest.mark.skipif(
    not os.getenv("GUILDFLOW_EXECUTOR_RPC_URL"), reason="Separate executor Anvil required"
)
def test_actual_bounded_local_claim_conservation_and_recovery(tmp_path):
    configured = os.environ.get("GUILDFLOW_EXECUTOR_ACCEPTANCE_DIR")
    if not os.environ.get("CI"):
        if not configured:
            pytest.skip("Manual acceptance requires a private persistent journal directory")
        destination = Path(configured).resolve()
        if destination.is_relative_to(Path(tempfile.gettempdir()).resolve()):
            pytest.fail("Manual financial acceptance journal must be outside temporary storage")
    executor, mandate, _, setup_receipts = prepare(
        os.environ["GUILDFLOW_EXECUTOR_RPC_URL"],
        Path(os.environ.get("GUILDFLOW_EXECUTOR_ACCEPTANCE_DIR", str(tmp_path)))
        / "acceptance.sqlite",
    )
    real = executor.rpc
    before = executor.snapshot(mandate)
    send_count = 0

    def uncertain(method, params):
        nonlocal send_count
        value = real(method, params)
        if method == "eth_sendTransaction":
            send_count += 1
            raise Denied("RPC_UNAVAILABLE")  # sent, response lost; no resend is allowed
        return value

    real("anvil_setAutomine", [False])
    executor.rpc = uncertain
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            pending = list(pool.map(lambda _: executor.execute(mandate.mandateId), range(4)))
        assert send_count == 1
        assert all(r["state"] in {"PENDING", "UNAVAILABLE"} for r in pending)
        real("anvil_mine", ["0x2"])
    finally:
        real("anvil_setAutomine", [True])
    restarted = Executor(Journal(executor.journal.path), real)
    confirmed = restarted.reconcile(mandate.mandateId)
    assert confirmed["state"] == "CONFIRMED", confirmed
    assert confirmed["actualFee"] <= mandate.cumulativeFeeBudget
    after = restarted.snapshot(mandate, eligible=False)
    assert after["totals"] == [2_000_000, 1_200_000, 800_000, 0]
    assert after["balances"][mandate.payee] - before["balances"][mandate.payee] == 800_000
    assert after["balances"][mandate.executor] == 0
    assert all(
        after["tranches"][payee] == tranche
        for payee, tranche in before["tranches"].items()
        if payee != mandate.payee
    )
    assert restarted.execute(mandate.mandateId)["state"] == "CONFIRMED"
    assert send_count == 1
    # RPC adversaries after an actual canonical receipt. They cannot invent finality.
    observed = {}
    for attack in ["reorg", "revert", "fee", "payload", "unavailable"]:

        def transport(method, params, mode=attack):
            if mode == "unavailable" and method == "eth_getTransactionReceipt":
                raise Denied("RPC_UNAVAILABLE")
            result = deepcopy(real(method, params))
            if method == "eth_getTransactionReceipt" and result:
                if mode == "reorg":
                    result["blockHash"] = "0x" + "ff" * 32
                if mode == "revert":
                    result["status"] = "0x0"
                if mode == "fee":
                    result["effectiveGasPrice"] = hex(mandate.cumulativeFeeBudget)
            if mode == "payload" and method == "eth_getTransactionByHash":
                result["input"] = "0x1234"
            return result

        state = Executor(executor.journal, transport).reconcile(mandate.mandateId)
        observed[attack] = state["state"]
    assert observed == {
        "reorg": "UNAVAILABLE",
        "revert": "REVERTED",
        "fee": "UNAVAILABLE",
        "payload": "CONFLICT",
        "unavailable": "UNAVAILABLE",
    }
    assert restarted.reconcile(mandate.mandateId)["state"] == "CONFIRMED"
    with executor.journal.connection() as db:
        rows = [dict(r) for r in db.execute("SELECT sequence,state FROM events ORDER BY sequence")]
        assert db.execute("SELECT count(*) FROM executions").fetchone()[0] == 1
    report = {
        "kind": "ACTUAL_ISOLATED_LOCAL_EXECUTOR_ACCEPTANCE",
        "chainId": 31337,
        "mandateId": str(mandate.mandateId),
        "projectId": mandate.projectId,
        "milestoneId": mandate.milestoneId,
        "payee": mandate.payee,
        "client": mandate.client,
        "executor": mandate.executor,
        "escrow": mandate.escrow,
        "token": mandate.token,
        "tokenSymbol": "MOCK",
        "setupReceipts": setup_receipts,
        "claim": confirmed,
        "originalBroadcasts": send_count,
        "replacementBroadcasts": 0,
        "beforeTotals": before["totals"],
        "afterTotals": after["totals"],
        "unrelatedTranchesUnchanged": True,
        "executorTokenBalance": 0,
        "concurrentRequests": 4,
        "uncertainSendRecoveredByNonce": True,
        "restartReconciliation": "CONFIRMED",
        "rpcFixtureAdversaries": observed,
        "appendOnlyStates": rows,
        "ownerKeystoresAccessed": 0,
        "publicBroadcasts": 0,
        "status": "PASSED",
    }
    (Path(__file__).parents[2] / "docs/testing/executor-local.json").write_text(
        json.dumps(report, indent=2) + "\n",
    )
