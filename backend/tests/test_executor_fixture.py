"""Fixture receipt timing; one original hash only, never a resend."""

import pytest

from scripts.executor_fixture import wait_receipt


def test_delayed_fixture_receipt_is_polled_without_resending():
    values = iter([None, None, {"status": "0x1"}])
    calls = []

    def rpc(method, params):
        calls.append((method, params))
        return next(values)

    assert wait_receipt(rpc, "hash", pause=lambda _: None) == {"status": "0x1"}
    assert calls == [("eth_getTransactionReceipt", ["hash"])] * 3


def test_pending_fixture_stays_uncertain_without_resending():
    with pytest.raises(RuntimeError, match="LOCAL_FIXTURE_PENDING_NO_RESEND"):
        wait_receipt(lambda *_: None, "hash", attempts=2, pause=lambda _: None)


def test_actual_revert_is_not_treated_as_pending():
    with pytest.raises(RuntimeError, match="LOCAL_FIXTURE_REVERTED"):
        wait_receipt(lambda *_: {"status": "0x0"}, "hash", pause=lambda _: None)
