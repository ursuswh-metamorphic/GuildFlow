import pytest

from scripts.acceptance_budget import AcceptanceBudget, BudgetError


def test_budget_phase_global_caps_and_no_reset(tmp_path):
    budget = AcceptanceBudget(tmp_path / "budget.json")
    budget.initialize()
    for phase, count in [("stage1", 2), ("stage2", 3), ("project", 4), ("diagnostics", 3)]:
        budget.reserve(phase, "synthetic test only", count)
    assert sum(r["reserved"] for r in budget.read()["reservations"]) == 12
    with pytest.raises(BudgetError, match="ALLOWANCE_EXHAUSTED"):
        budget.reserve("project", "must not run")
    with pytest.raises(FileExistsError):
        budget.initialize()
    assert len(budget.read()["reservations"]) == 4


def test_unused_reservation_not_reclaimed_and_record_cannot_change(tmp_path):
    budget = AcceptanceBudget(tmp_path / "budget.json")
    budget.initialize()
    identity = budget.reserve("project", "one job", 4)
    budget.finish(identity, 1, "FAILED", {"requests": 1})
    with pytest.raises(BudgetError, match="ALLOWANCE_EXHAUSTED"):
        budget.reserve("project", "another job")
    with pytest.raises(BudgetError, match="ALREADY_RECORDED"):
        budget.finish(identity, 0, "SUCCEEDED", {})
    assert budget.read()["reservations"][0]["actualRequests"] == 1


def test_busy_or_altered_budget_fails_before_reservation(tmp_path):
    budget = AcceptanceBudget(tmp_path / "budget.json")
    budget.initialize()
    budget.lock.write_text("another operation")
    with pytest.raises(BudgetError, match="BUDGET_BUSY"):
        budget.reserve("stage1", "extract")
    assert budget.lock.read_text() == "another operation"
    budget.lock.unlink()
    state = budget.read()
    state["limit"] = 999
    budget.write(state)
    with pytest.raises(BudgetError, match="CONFIGURATION_CHANGED"):
        budget.reserve("stage1", "extract")


def test_followup_is_a_separate_four_call_ledger(tmp_path):
    from scripts.acceptance_budget import ProjectFollowupBudget

    budget = ProjectFollowupBudget(tmp_path / "followup.json")
    budget.initialize()
    budget.reserve("project", "one new job", 4)
    with pytest.raises(BudgetError, match="EXHAUSTED"):
        budget.reserve("project", "no extra job")
    with pytest.raises(BudgetError, match="CONFIGURATION_CHANGED"):
        AcceptanceBudget(budget.path).read()


def test_product_job_does_not_reclaim_old_followup_or_allow_extra_calls(tmp_path):
    from scripts.acceptance_budget import ProductAcceptanceBudget, ProjectFollowupBudget

    old = ProjectFollowupBudget(tmp_path / "old.json")
    old.initialize()
    identity = old.reserve("project", "failed previous job", 4)
    old.finish(identity, 3, "FAILED", {"requests": 3})
    before = old.path.read_bytes()
    current = ProductAcceptanceBudget(tmp_path / "product.json")
    current.initialize()
    current.reserve("project", "new explicitly authorized job", 4)
    with pytest.raises(BudgetError, match="EXHAUSTED"):
        current.reserve("project", "no implicit extra job")
    assert old.path.read_bytes() == before
