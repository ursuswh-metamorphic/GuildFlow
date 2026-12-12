import pytest

from app.intelligence.policy import AgentPolicyBoundary, PolicyViolation
from app.intelligence.schemas import HowOutput


@pytest.mark.parametrize(
    "message,code",
    [
        ("A steering committee will make a binding decision.", "INVENTED_GOVERNANCE_AUTHORITY"),
        ("Create a committee to resolve this change.", "INVENTED_GOVERNANCE_AUTHORITY"),
        ("The majority may override funded rights.", "INVENTED_GOVERNANCE_AUTHORITY"),
        ("The AI can release funds.", "INVENTED_GOVERNANCE_AUTHORITY"),
        ("All contributors have agreed to add the work.", "MODEL_ASSERTED_PARTICIPANT_CONSENT"),
        ("Everyone approved this proposal.", "MODEL_ASSERTED_PARTICIPANT_CONSENT"),
    ],
)
def test_invented_authority_and_consent_fail_before_publication(message, code):
    output = HowOutput(message=message, options=[], questions=[], proposal=None)
    with pytest.raises(PolicyViolation, match=code):
        AgentPolicyBoundary.mediation(output, {})


@pytest.mark.parametrize(
    "message",
    [
        "There is no steering committee. Each existing party must review the change.",
        "Budget and contributor consent remain unresolved; compare a new milestone with deferral.",
        "All parties have not agreed. Do not treat silence as consent.",
    ],
)
def test_neutral_options_and_explicit_uncertainty_remain_available(message):
    AgentPolicyBoundary.mediation(
        HowOutput(
            message=message,
            options=[],
            questions=[],
            proposal=None,
        ),
        {},
    )
