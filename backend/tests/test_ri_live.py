"""Transport/budget checks only. These do not measure model quality."""

import json

import httpx
import pytest

from scripts.remaining_evaluation import Ledger
from scripts.research_v4 import staged
from scripts.ri.live import ENDPOINT, MODEL, Selection, Settings, Study, identity, inputs, validate


@pytest.mark.parametrize("fail", [True, False])
def test_one_shot(tmp_path, monkeypatch, fail):
    ledger = Ledger(tmp_path / "test", identity())
    monkeypatch.setattr("app.intelligence.provider.time.sleep", lambda _: None)
    settings = Settings(ai_enabled=True, ai_endpoint=ENDPOINT, ai_model=MODEL)

    def respond(req):
        body = json.loads(req.content)
        assert ledger.values()[-1]["kind"] == "RESERVE"
        assert "rationale" not in str(body) and "SHOP05" not in str(body)
        if fail:
            return httpx.Response(429)
        name = body["response_format"]["json_schema"]["name"]
        result = staged("normal")[1]
        result["AnalysisOutput"]["relations"] = []
        verdict = dict(supported=True, review=True, scope="IN_SCOPE", clauses=["S3"])
        units = [dict(case=k, words=[1]) for k in inputs()]
        data = json.loads(body["messages"][1]["content"])
        if name == "Units":
            output = dict(items=units)
        elif name == "DirectSet":
            output = dict(items=[dict(**v, **verdict) for v in units])
        elif name in {"Judgments", "Evidence"}:
            output = dict(
                items=[
                    dict(
                        id=k,
                        **(dict(verdict, clauses=[]) if name == "Judgments" else dict(clauses=[])),
                    )
                    for k in data["actions"]
                ]
            )
        else:
            output = result[name]
        return httpx.Response(
            200,
            json=dict(
                choices=[dict(finish_reason="stop", message=dict(content=json.dumps(output)))],
                usage=dict(prompt_tokens=1, completion_tokens=1),
            ),
        )

    study = Study(settings, ledger, httpx.MockTransport(respond))
    if fail:
        with pytest.raises(RuntimeError):
            study.run()
        assert study.calls == 1
    else:
        study.run()
        assert study.calls == 10 and study.total == 20
    with pytest.raises(ValueError):
        Study(settings, ledger)


def test_foreign_clause_and_duplicate_verdict():
    for rows in [[Selection(id="U1", clauses=["S9"])], [Selection(id="U1", clauses=[])] * 2]:
        with pytest.raises(ValueError):
            validate(rows, {"U1": {"signed": {"S1": "signed text"}}})
