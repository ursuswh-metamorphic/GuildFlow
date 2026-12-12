"""Preparation-only schema/authority checks; no human decisions or model calls."""

import pytest
from pydantic import ValidationError

from app.intelligence.policy import PolicyViolation
from scripts.prepare_option_one import ReviewPreparation, validate_preparation


def draft():
    return {
        "scope": "New unfunded work only",
        "deliverables": [
            {
                "title": "Proposed work",
                "acceptanceCriteria": ["Review"],
                "dependencies": [],
                "suggestedResponsibleParticipantId": who,
            }
            for who in ["a", "b", "c"]
        ],
        "illustrativeBudgetUnits": "2000000",
        "illustrativeSubmissionDeadline": "2027-01-15T23:59:00Z",
        "assumptions": ["Unapproved review placeholder"],
        "unresolvedDecisions": ["Price and schedule need review"],
        "sourceIds": ["event:request"],
        "rationale": "Owner selected direction only",
        "humanFinancialApproval": False,
    }


@pytest.mark.parametrize(
    "field,value", [("illustrativeBudgetUnits", "3000000"), ("humanFinancialApproval", True)]
)
def test_model_cannot_change_financial_placeholder_or_assert_approval(field, value):
    with pytest.raises(ValidationError):
        ReviewPreparation.model_validate({**draft(), field: value})


@pytest.mark.parametrize(
    "field,value,code",
    [
        ("sourceIds", ["other-project:secret"], "FOREIGN_PROPOSAL"),
        ("scope", "Everyone has approved the new budget", "MODEL_ASSERTED_PARTICIPANT_CONSENT"),
    ],
)
def test_preparation_cannot_invent_sources_or_consent(field, value, code):
    output = ReviewPreparation.model_validate({**draft(), field: value})
    with pytest.raises(PolicyViolation, match=code):
        validate_preparation(output, {"sources": [{"id": "event:request"}]}, ["a", "b", "c"])
