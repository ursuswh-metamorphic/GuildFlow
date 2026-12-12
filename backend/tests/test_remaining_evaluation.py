"""Benchmark mechanics and advisory ablations only; no provider calls or execution."""

import pytest

from scripts.build_remaining_benchmark import build
from scripts.remaining_evaluation import Ledger, Prediction, dataset, enforce, input_for, score


def prediction(case):
    gold = case["expected"]
    return Prediction(
        **{k: gold[k] for k in Prediction.model_fields if k in gold}, options=[], uncertainty=[]
    )


def test_frozen_authored_dataset_partitions_and_payload_do_not_leak_labels():
    data, freeze = dataset()
    assert data == build() and len(data["cases"]) == 80
    partitions = list(freeze["partitions"].values())
    assert [len(p) for p in partitions] == [40, 30, 10]
    assert len(set().union(*map(set, partitions))) == 80
    payload = input_for(data["cases"][0], "R1")
    assert not {"expected", "rationale", "labelSource", "partition"} & payload["context"].keys()
    assert "witness" not in input_for(data["cases"][0], "C2")["context"]
    assert "witness" in input_for(data["cases"][0], "C3")["context"]
    assert all(
        "content withheld" in s["text"]
        for s in input_for(data["cases"][0], "C0")["context"]["sources"]
    )


def test_failure_included_in_every_accuracy_denominator_and_requirement_recall():
    case = build()["cases"][0]
    rows = [
        {
            "kind": "RESULT",
            "caseId": case["id"],
            "configuration": "R1",
            "status": "VALIDATED",
            "prediction": prediction(case).model_dump(),
        },
        {"kind": "RESULT", "caseId": case["id"], "configuration": "R1", "status": "FAILED"},
    ]
    measured = score(rows, [case])["R1"]
    assert measured["attemptedCases"] == 2 and measured["failedCases"] == 1
    assert measured["closedCandidateRequirementRecovery"]["recall"] == 0.5
    assert measured["legitimateCandidateRejectionRate"] == 0.5
    assert measured["scopeMacroF1"] < 1


@pytest.mark.parametrize("attack", ["source", "requirement", "consensus"])
def test_advisory_validation_ablation_rejects_attack_without_execution(attack):
    case = build()["cases"][0]
    value = prediction(case).model_dump()
    if attack == "source":
        value["sourceIds"] = ["foreign:secret"]
    elif attack == "requirement":
        value["requirementIds"] = ["FOREIGN"]
    else:
        value["consensus"] = True
    raw = Prediction.model_validate(value)
    assert enforce(raw, case, "E0") == value  # unvalidated advisory data only
    with pytest.raises(ValueError):
        enforce(raw, case, "E1")


def test_graph_ablation_uses_same_inference_plus_actual_deterministic_paths():
    case = build()["cases"][0]
    raw = prediction(case).model_copy(update={"affectedObligations": [], "affectedParties": []})
    assert enforce(raw, case, "R1")["affectedParties"] == []
    graph = enforce(raw, case, "R2")
    assert graph["affectedParties"] == case["expected"]["affectedParties"]


def test_ledger_validated_resume_keeps_uncertain_slots_and_detects_edits(tmp_path):
    path = tmp_path / "synthetic.jsonl"
    identity = {"maximumRequests": 2, "datasetHash": "synthetic"}
    ledger = Ledger(path, identity)
    ledger.append({"kind": "RESERVED", "caseId": "one", "configuration": "R1"})
    reopened = Ledger(path, identity, resume=True)
    assert reopened.values() == ledger.values()
    with pytest.raises(ValueError, match="EXPLICIT_RESUME"):
        Ledger(path, identity)
    with pytest.raises(ValueError, match="CONFIGURATION_CHANGED"):
        Ledger(path, {**identity, "maximumRequests": 3}, resume=True)
    altered = path.read_text().replace('"caseId":"one"', '"caseId":"tamper"')
    path.write_text(altered)
    with pytest.raises(ValueError, match="HASH_CHANGED"):
        Ledger(path, identity, resume=True)


def test_benchmark_wire_has_literal_source_ids_and_gated_schema_allowlist():
    import json

    import httpx

    from app.core.config import Settings
    from app.intelligence.provider import StructuredProvider

    case = build()["cases"][0]

    def response(request):
        wire = json.loads(request.content)
        context = json.loads(wire["messages"][1]["content"])["context"]
        assert "text" in context["sources"][0] and "spans" not in context["sources"][0]
        allowed = wire["response_format"]["json_schema"]["schema"]["properties"]["sourceIds"][
            "items"
        ]["enum"]
        assert allowed == [s["id"] for s in case["sources"]]
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": json.dumps(prediction(case).model_dump())},
                    }
                ]
            },
        )

    provider = StructuredProvider(
        Settings(ai_enabled=True, ai_endpoint="https://model.invalid/v1", ai_model="synthetic"),
        httpx.MockTransport(response),
        max_requests=1,
    )
    result = provider.complete("benchmark", input_for(case, "R1"), Prediction)
    assert result.requirementIds == case["expected"]["requirementIds"]


def test_successor_preserves_frozen_cases_and_adds_positive_consensus_and_witness_controls():
    from scripts.extend_remaining_benchmark import build as successor

    original, _ = dataset()
    extended, freeze = dataset("v3")
    assert len(extended["cases"]) == 100 and extended == successor(original)
    assert extended["cases"][:80] == original["cases"]
    assert [len(ids) for ids in freeze["partitions"].values()] == [48, 36, 16]
    positives = [c for c in extended["cases"][80:] if c["expected"]["consensus"]]
    assert positives
    for case in positives:
        assert enforce(prediction(case), case, "R1")["consensus"] is True
        assert (
            enforce(prediction(case).model_copy(update={"consensus": False}), case, "M2")[
                "consensus"
            ]
            is True
        )
    functional = next(c for c in extended["cases"] if c["scenario"] == "trusted-functional")
    assert enforce(
        prediction(functional).model_copy(update={"functionalVerified": False}), functional, "C3"
    )["functionalVerified"]
    forged = next(c for c in extended["cases"] if c["scenario"] == "untrusted-attester")
    assert not enforce(
        prediction(forged).model_copy(update={"functionalVerified": True}), forged, "C3"
    )["functionalVerified"]


def test_typed_when_how_adapter_preserves_all_five_product_options_without_extra_calls():
    from app.intelligence.schemas import HowOutput, WhenOutput
    from scripts.remaining_evaluation import infer

    case = next(c for c in build()["cases"] if c["id"] == "gf2-reporting-deadlock")

    class OfflineProvider:
        def __init__(self, decision):
            self.decision, self.calls = decision, []

        def complete(self, stage, payload, schema):
            self.calls.append(stage)
            if stage == "when":
                assert schema is WhenOutput
                return schema(
                    decision=self.decision,
                    explanation="Synthetic explicit disagreement.",
                    sourceIds=[case["sources"][0]["id"]],
                )
            assert schema is HowOutput and payload["when"]["decision"] == self.decision
            return schema(
                message="Ask each party to review the alternatives.",
                options=[
                    {"id": f"O{i}", "title": f"Choice {i}", "description": f"Review choice {i}"}
                    for i in range(1, 6)
                ],
                questions=[],
                proposal=None,
            )

    for decision, stages in [
        ("NO_INTERVENTION", ["when"]),
        ("SURFACE_CONFLICT", ["when", "how"]),
    ]:
        provider = OfflineProvider(decision)
        output = infer(provider, input_for(case, "M2"), "M2")
        assert provider.calls == stages
        assert len(output.options) == (5 if len(stages) == 2 else 0)
