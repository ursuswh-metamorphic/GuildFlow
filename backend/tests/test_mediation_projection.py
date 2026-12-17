import json
from copy import deepcopy

from app.intelligence.service import mediation_analysis


def test_composition_omits_only_repeated_model_explanations_and_preserves_server_record():
    result = {
        "analysis": {
            "requirements": [
                {
                    "id": "R1",
                    "statement": "Add a separate calendar.",
                    "classification": "FUNCTIONAL",
                    "citations": [
                        {"sourceId": "event:request", "start": 0, "end": 3, "quote": "Add"}
                    ],
                    "uncertainties": ["Cost unknown"],
                }
            ],
            "scope": {
                "label": "OUT_OF_SCOPE",
                "explanation": "model prose " * 500,
                "agreementCitations": [],
                "affectedSourceIds": ["signed:scope"],
            },
            "relations": [{"explanation": "model relation prose " * 500}],
            "questions": [],
        },
        "grounding": {
            "assessments": [
                {
                    "requirementId": "R1",
                    "status": "SUPPORTED",
                    "explanation": "model entailment prose " * 500,
                }
            ]
        },
        "impacts": [
            {
                "sourceId": "party:one",
                "level": "INDIRECT",
                "path": [{"source": "signed:scope", "target": "party:one"}],
            }
        ],
        "estimates": {"cost": None},
        "evidenceAlignment": "NOT_ASSESSED_PRIVATE_BYTES_WITHHELD",
    }
    before = deepcopy(result)
    projected = mediation_analysis(result)
    assert (
        projected["analysis"]["requirements"][0]["citations"]
        == result["analysis"]["requirements"][0]["citations"]
    )
    assert projected["grounding"]["assessments"] == [{"requirementId": "R1", "status": "SUPPORTED"}]
    assert projected["analysis"]["scope"]["label"] == "OUT_OF_SCOPE"
    assert projected["impacts"] == [
        {"sourceId": "party:one", "level": "INDIRECT", "linkBasis": "UNVERIFIED"}
    ]
    assert len(json.dumps(projected)) < len(json.dumps(result)) / 4
    assert result == before
