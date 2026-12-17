import json

import httpx
import pytest
from test_research_scope import config

from scripts.remaining_evaluation import Ledger
from scripts.research_choices import identity, run, summary


def test_only_three_cases_blind_judge_and_complete_cost(tmp_path):
    ledger = Ledger(tmp_path / "log", identity())

    def answer(req):
        data = json.loads(json.loads(req.content)["messages"][1]["content"])
        assert [c["caseId"] for c in data["cases"]] == list("DEF")
        if "atoms" in data:
            assert len(data["atoms"]) == 5
            assert "alternatives" not in str(data)
            assert data["atoms"][-1]["action"] == "Upload captions"
            out = dict(
                reviewCases=[],
                decisions=[
                    dict(
                        atomId=a["atomId"],
                        grounding="SUPPORTED",
                        scope="IN_SCOPE",
                        clauseIds=[a["caseId"] + "-S1"],
                    )
                    for a in data["atoms"]
                ],
            )
        else:
            assert all("signed" not in c for c in data["cases"])
            out = dict(D="SEPARATE", E="WHOLE", F="SHARED")
        return httpx.Response(
            200,
            json={
                "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(out)}}],
                "usage": {"prompt_tokens": 50, "completion_tokens": 40},
            },
        )

    run(config(), ledger, httpx.MockTransport(answer))
    result = summary(ledger.path)
    assert result["metrics"]["matched"] == 5 and result["metrics"]["joint"] == 3
    assert result["metrics"]["unsupportedPositive"] == 2 and result["requests"] == 2
    with pytest.raises(ValueError):
        run(config(), ledger, httpx.MockTransport(answer))
    local = Ledger(tmp_path / "local", identity(True))
    run(config(), local, httpx.MockTransport(answer), local=True)
    check = summary(local.path, local=True)
    assert check["requests"] == 1 and check["metrics"]["matched"] == 5
    assert check["choice"] == result["choice"]
    assert local.values()[1]["inputHash"] == ledger.values()[2]["inputHash"]
    assert check["metrics"]["unsupportedPositive"] == 2
    with pytest.raises(ValueError):
        summary(local.path)
