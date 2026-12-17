import json

import httpx
import pytest

from app.core.config import Settings
from app.intelligence.provider import TASKS
from scripts.remaining_evaluation import Ledger
from scripts.research_free import ENDPOINT, MODEL, contexts, study
from scripts.research_summary import PROMPT_VERSION, decisions, summarize
from scripts.research_v4 import FROZEN, staged


def fixture_ledger(tmp_path):
    return Ledger(
        tmp_path / "mock.jsonl",
        dict(
            dataset=FROZEN,
            model=MODEL,
            endpoint=ENDPOINT,
            prompt=PROMPT_VERSION,
            maximum=12,
            paidUSD=0,
        ),
    )


def test_authorization_scope_and_error_stop(tmp_path):
    ledger = fixture_ledger(tmp_path)
    assert [c["focusIssueId"] for c in contexts()] == ["export", "billing"]
    for ctx in contexts():
        assert "expected" not in json.dumps(ctx)
        assert ctx["projectId"] == "synthetic-evaluation-only"
    cfg = Settings(ai_enabled=True, ai_endpoint=ENDPOINT, ai_model=MODEL)

    def deny(req):
        assert ledger.values()[-1]["kind"] == "RESERVED"
        return httpx.Response(429)

    assert not study(cfg, ledger, httpx.MockTransport(deny))
    assert len(ledger.rows) == 3
    assert ledger.values()[-1]["error"] == "PROVIDER_HTTP_ERROR"
    assert "verifyAtoms" not in TASKS
    with pytest.raises(ValueError, match="NO_RESUME"):
        study(cfg, ledger, httpx.MockTransport(deny))
    report = summarize(ledger.path)
    assert report["requests"] == 1 and report["stoppedOnFailure"]
    assert report["results"][0]["httpStatus"] == 429
    ledger.append({"kind": "RESERVED"})
    with pytest.raises(ValueError, match="UNEXPECTED_CONTINUATION"):
        summarize(ledger.path)


@pytest.mark.parametrize("mixed,requests,label", [(True, 8, "AMBIGUOUS"), (False, 12, "IN_SCOPE")])
def test_two_arms_use_at_most_twelve_requests(tmp_path, monkeypatch, mixed, requests, label):
    if not mixed:
        # Exercise the full cap with clean mock inputs. The original export and
        # billing discussions now stop before timing and composition.
        fixtures = contexts()
        for ctx in fixtures:
            ctx["sources"][1]["text"] = "Add an offline report."
            ctx["sources"][0]["text"] = "Add an offline report."
        monkeypatch.setattr("scripts.research_free.contexts", lambda: fixtures)
        monkeypatch.setattr("scripts.research_summary.contexts", lambda: fixtures)
    ledger = fixture_ledger(tmp_path)
    cfg = Settings(
        ai_enabled=True,
        ai_endpoint=ENDPOINT,
        ai_model=MODEL,
        ai_estimated_request_token_budget=7200,
        ai_max_output_tokens=1600,
    )

    def respond(req):
        body = json.loads(req.content)
        name = body["response_format"]["json_schema"]["name"]
        ctx = json.loads(body["messages"][1]["content"])["context"]
        output = staged("normal")[1]
        output["AnalysisOutput"]["relations"] = []
        if name == "Split":
            text = ctx["sources"][0]["spans"][0]["quote"]
            answer = {"atoms": [{"statement": text, "quote": text}]}
        elif name == "Batch":
            answer = {
                "assessments": [
                    dict(
                        atomId="R1",
                        requestGrounding="SUPPORTED",
                        scope="IN_SCOPE",
                        signedQuote=ctx["sources"][0]["spans"][0]["quote"],
                    )
                ]
            }
        else:
            answer = output[name]
        return httpx.Response(
            200,
            json={
                "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(answer)}}],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1},
            },
        )

    assert study(cfg, ledger, httpx.MockTransport(respond))
    assert len([v for v in ledger.values() if v.get("kind") == "RESERVED"]) == requests
    assert "atomize" not in TASKS
    report = summarize(ledger.path)
    assert report["requests"] == requests and report["reportedTokens"] == requests * 2
    assert "offline report" not in json.dumps(report)
    assert "Export CSV" not in json.dumps(report)
    assert [r["decisions"]["groupScope"] for r in report["results"] if r["arm"] == "product"] == [
        label,
        label,
    ]
    assert "scope" not in report["results"][0]["decisions"]["items"][0]
    ledger.path.write_text(ledger.path.read_text().replace("Scripted", "Changed"))
    with pytest.raises(ValueError, match="LEDGER_HASH_CHANGED"):
        summarize(ledger.path)


def test_duplicate_does_not_get_extra_credit():
    ctx = contexts()[0]
    output = dict(
        atoms=[dict(atomId=i, statement="Export CSV", quote="Export CSV") for i in ("R1", "R2")],
        assessments=[
            dict(
                atomId=i, scope="IN_SCOPE", requestGrounding="SUPPORTED", signedQuote="Export CSV."
            )
            for i in ("R2", "R1")
        ],
    )
    result = decisions(output, "atomic", ctx)
    assert result["literalMatches"] == 1
    assert [r["scopeMatch"] for r in result["items"]] == [True, None]
