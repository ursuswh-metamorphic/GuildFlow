"""The owner-approved demo operator cannot access financial or voting routes."""

import pytest

from scripts.submit_option_one import approved_terms, mutate


@pytest.mark.parametrize(
    "route",
    ["/api/v1/votes", "/api/v1/agreements/x/signatures", "/api/v1/projects/x/settlement/prepare"],
)
def test_operator_refuses_unapproved_action_before_http(route):
    with pytest.raises(RuntimeError, match="UNAUTHORIZED_GOVERNANCE_OPERATOR_ROUTE"):
        mutate(None, route, {})


def test_approved_review_terms_conserve_and_do_not_edit_funded_id():
    terms = approved_terms()
    assert terms["milestoneId"] == "0x" + "02" * 32
    assert sum(int(a["amount"]) for a in terms["allocations"]) == int(terms["budget"]) == 2_000_000
    assert [a["amount"] for a in terms["allocations"]] == ["800000", "500000", "700000"]
    assert terms["challengeSeconds"] == "60"
