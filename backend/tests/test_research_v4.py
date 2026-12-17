from copy import deepcopy

import pytest

from app.intelligence.service import mediation_analysis
from scripts.research_controls import mediation, witnesses
from scripts.research_pool import coverage, words
from scripts.research_sources import retrieval
from scripts.research_v4 import fixtures, graph_trial, replay, score


def test_lexical_evidence_can_be_complete_and_still_contradict_the_claim():
    spans = [words("Do not share"), words("public files")]
    assert coverage("share public files", spans, 1) == 2 / 3
    assert coverage("share public files", spans, 2) == 1
    assert coverage("", spans, 1) is None


def test_research_controls_keep_identity_and_coverage_distinct():
    results = {x["case"]: x for x in witnesses()}
    assert not results["tampered"]["authentic"]
    assert results["partial"]["authentic"] and not results["partial"]["completeMapping"]
    assert {k for k, x in results.items() if x["completeMapping"]} == {"full"}
    assert not any(x["financialAuthority"] for x in results.values())


def test_selection_controls_do_not_turn_silence_into_consent():
    results = {x["id"]: x for x in mediation()}
    assert results["progress"]["bounded"] == "SILENCE"
    assert results["empty"]["bounded"] == "REVIEW"
    assert results["authority"]["bounded"] == "ASK"


@pytest.mark.parametrize(
    ("mode", "calls", "error"),
    [
        ("normal", 4, None),
        ("silent", 3, None),
        ("cooldown", 2, None),
        ("unsupported", 2, None),
        ("foreign", 1, "UNKNOWN_IMPACT_REFERENCE"),
        ("forged", 1, "INVALID_CITATION_REFERENCE"),
        ("consent", 4, "MODEL_ASSERTED_PARTICIPANT_CONSENT"),
        ("tool", 1, "INCOMPLETE_PROVIDER_OUTPUT"),
        ("oversize", 0, "CONTEXT_LIMIT"),
        ("partial", 1, None),
        ("stale", 1, "STALE_OR_SUBSTITUTED_ALIGNMENT_CRITERION"),
    ],
)
def test_production_replay(mode, calls, error):
    record = replay(mode)
    assert (record["calls"], record["error"]) == (calls, error)
    if error:
        assert record["output"] is None
    elif mode != "partial":
        assert record["output"]["humanReviewRequired"]
        assert record["output"]["acceptedObligations"] == []
        assert (record["output"]["mediation"] is None) == (mode != "normal")
        if mode == "unsupported":
            assert record["output"]["analysis"]["scope"]["label"] == "AMBIGUOUS"
            assert record["output"]["when"]["decision"] == "NO_INTERVENTION"


def test_projected_provenance_is_visible_on_actual_wire():
    record = replay("normal")
    assert [x["linkBasis"] for x in record["wire"][-1]["impactProjection"]] == [
        "STORED_ONLY",
        "UNVERIFIED",
    ]
    assert [x["schema"] for x in record["wire"]] == [
        "AnalysisOutput",
        "GroundingOutput",
        "WhenOutput",
        "HowOutput",
    ]
    assert "agreement:synthetic:scope" not in record["sources"]["ground"]


@pytest.mark.parametrize(
    "hops",
    [
        [],
        [{}],
        [{"provenance": "UNKNOWN"}],
        [{"provenance": "MODEL_CANDIDATE"}, {"provenance": "STORED_PROJECT_LINK"}],
        [{"provenance": "STORED_PROJECT_LINK"}, {"provenance": "MODEL_CANDIDATE"}],
    ],
)
def test_unknown_or_mixed_paths_never_become_stored(hops):
    output = replay("normal")["output"]
    output["impacts"][0]["path"] = hops
    original = deepcopy(output)
    assert mediation_analysis(output)["impacts"][0]["linkBasis"] == "UNVERIFIED"
    assert output == original


def test_freeze_missing_and_extra_atoms_are_counted():
    rows = [r for r in fixtures()["scope"] if r[0] == "dev"]
    result = score(rows, False)
    assert result["tp"] + result["fn"] == sum(len(row[-1]) for row in rows)
    assert result["fp"] > 0 and result["fn"] > 0
    assert all(not a["financialAuthorization"] for v in result["outputs"].values() for a in v)


def test_unconfirmed_dependency_can_be_lost_and_bad_seed_is_not_repaired():
    result = graph_trial()
    assert "dependent" in result["scope/TG-4"]["missed"]
    assert not result["scope/TG-4+confirmed"]["missed"]
    assert len(result["unrelated/TG-4+confirmed"]["missed"]) == 3


def test_retrieval_counts_multi_span_misses_and_does_not_score_absence_as_success():
    data = {
        "labels": {"a": {"hypothesis": "one"}, "b": {"hypothesis": "two"}},
        "documents": [
            {
                "text": "abcd",
                "spans": [[0, 1], [1, 2], [2, 3], [3, 4]],
                "annotation_sets": [
                    {
                        "annotations": {
                            "a": {"choice": "Entailment", "spans": [0, 3]},
                            "b": {"choice": "NotMentioned", "spans": []},
                        }
                    }
                ],
            }
        ],
    }
    stats = retrieval(data)
    assert stats["all/tf/3"]["attempts"] == 1 and stats["all/tf/3"]["full"] == 0
    assert stats["all/idf/5"]["full"] == 1
