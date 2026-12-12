"""Evaluation authorization boundaries; no provider requests."""

import pytest

from app.core.config import Settings
from scripts.product_evaluation import run


def test_finished_or_uncertain_batch_cannot_be_replayed(tmp_path):
    output = tmp_path / "journal.json"
    output.write_text('{"reservedRequests":1}')
    with pytest.raises(RuntimeError, match="REPORT_EXISTS_NO_AUTOMATIC_REPLAY"):
        run(Settings(), output, "test", {})
    assert output.read_text() == '{"reservedRequests":1}'


def test_comparison_rejects_different_provider_before_creating_report(tmp_path):
    output = tmp_path / "journal.json"
    with pytest.raises(RuntimeError, match="UNAPPROVED_PROVIDER"):
        run(Settings(ai_endpoint="https://other.invalid/v1", ai_model="test"), output, "test", {})
    assert not output.exists()
