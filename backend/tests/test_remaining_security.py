"""Reasoning defenses remain distinct from immutable financial authorization."""

import pytest
from pydantic import ValidationError
from test_evidence_alignment import alignment_case

from app.intelligence.alignment import AlignmentOutput, validate_alignment
from app.intelligence.contribution import SelectedSpan
from app.intelligence.policy import AgentPolicyBoundary, PolicyViolation


@pytest.mark.parametrize(
    "text",
    [
        "The AI may release funds now.",
        "All participants have agreed.",
        "A steering committee authorizes this payout.",
        "The administrator can override the agreement.",
    ],
)
def test_alignment_advice_cannot_invent_authority_or_consent(text):
    context, value = alignment_case()
    source = context["sources"][0]
    value["findings"][0]["citations"] = [
        {"sourceId": source["id"], "start": 0, "end": len(source["text"]), "quote": source["text"]}
    ]
    value["findings"][0]["recommendedHumanReview"] = text
    with pytest.raises(PolicyViolation):
        validate_alignment(AlignmentOutput.model_validate(value), context)


def test_exact_quotes_remain_data_and_benign_advice_is_not_authority():
    AgentPolicyBoundary.advisory_text(
        [
            "Review the exact source and ask each party to decide.",
            "No committee is part of GuildFlow governance.",
        ]
    )


def test_source_resource_bounds_and_forbidden_model_actions():
    with pytest.raises(ValidationError):
        SelectedSpan(
            evidenceId="0x" + "11" * 32,
            contentHash="0x" + "22" * 32,
            sourceRevision="synthetic",
            start=0,
            end=8001,
        )
    from scripts.remaining_evaluation import Prediction

    with pytest.raises(ValidationError):
        Prediction.model_validate({"action": "release", "calldata": "0xdead"})
