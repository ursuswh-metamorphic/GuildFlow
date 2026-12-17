import json

import httpx
import pytest

from app.core.config import Settings
from app.intelligence.policy import PolicyViolation
from app.intelligence.provider import TASKS
from scripts.remaining_evaluation import Ledger
from scripts.research_scope import (
    ENDPOINT,
    MODEL,
    Segmentation,
    Verification,
    bind,
    identity,
    run,
    sources,
    verify,
)
from scripts.score_scope import report


def config():
    return Settings(
        ai_enabled=True,
        ai_model=MODEL,
        ai_endpoint=ENDPOINT,
        ai_max_output_tokens=1800,
        ai_estimated_request_token_budget=7200,
    )


def test_equal_calls_no_label_leak_and_independent_verification(tmp_path):
    ledger = Ledger(tmp_path / "fixture.jsonl", identity())
    payloads = []

    def reply(req):
        body = json.loads(req.content)
        payload = json.loads(body["messages"][1]["content"])
        assert ledger.values()[-1]["kind"] == "RESERVED"
        assert str(req.url) == ENDPOINT + "/chat/completions"
        assert all("topic" not in x and "expected" not in x for x in payload["cases"])
        payloads.append(payload)
        if "atoms" in payload:
            assert all(set(a) == {"atomId", "caseId", "action"} for a in payload["atoms"])
            assert all(set(x) == {"caseId", "discussion", "signed"} for x in payload["cases"])
            out = dict(
                reviewCases=[],
                decisions=[
                    dict(
                        atomId=a["atomId"],
                        grounding="SUPPORTED",
                        scope="INSUFFICIENT_INFORMATION",
                        clauseIds=[],
                    )
                    for a in payload["atoms"]
                ],
            )
        else:
            assert all(set(x) == {"caseId", "discussion"} for x in payload["cases"])
            out = dict(
                actions=[
                    dict(caseId=x["caseId"], parts=[x["discussion"]]) for x in payload["cases"]
                ]
            )
        return httpx.Response(
            200,
            json={
                "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(out)}}],
                "usage": {"prompt_tokens": 80, "completion_tokens": 60},
            },
        )

    assert run(config(), ledger, httpx.MockTransport(reply))
    assert len(payloads) == 8 and payloads[:2] == payloads[2:4] and payloads[4:6] == payloads[6:]
    assert "judgeScope" not in TASKS
    summary = report(ledger.path)
    assert summary["requests"] == 8 and summary["tokens"] == 1120
    assert summary["metrics"]["plain"]["expected"] == 10
    assert summary["metrics"]["plain"]["matched"] == 2
    assert summary["metrics"]["plain"]["joint"] == 1
    assert "invoices" not in json.dumps(summary)
    with pytest.raises(ValueError):
        run(config(), ledger, httpx.MockTransport(reply))


def test_quota_stops_without_retry(tmp_path):
    ledger = Ledger(tmp_path / "fixture.jsonl", identity())
    assert not run(config(), ledger, httpx.MockTransport(lambda _: httpx.Response(429)))
    assert len(ledger.rows) == 3
    assert ledger.values()[-1]["failure"] == "PROVIDER_HTTP_ERROR"
    assert report(ledger.path)["metrics"] == {}
    ledger.append({"kind": "RESERVED"})
    with pytest.raises(ValueError, match="extra records"):
        report(ledger.path)


@pytest.mark.parametrize(
    "pieces",
    [
        ["Upload", "captions", "videos"],
        ["Upload", "cats"],
        ["load"],
        [" "],
        ["Upload videos", "videos"],
    ],
)
def test_reject_unbound_or_reordered_fragments(pieces):
    with pytest.raises(PolicyViolation, match="INVALID_REQUEST_SPAN"):
        bind(sources("F"), Segmentation(actions=[dict(caseId="F", parts=pieces)]))


def test_shared_verb_and_cross_case_citations():
    src = sources("F")
    actions = bind(
        src,
        Segmentation(
            actions=[
                dict(caseId="F", parts=["Upload videos"]),
                dict(caseId="F", parts=["Upload", "captions"]),
            ]
        ),
    )
    assert actions[1]["spans"] == [[0, 6], [18, 26]]

    def verdict(i, clause):
        return dict(atomId=i, grounding="SUPPORTED", scope="IN_SCOPE", clauseIds=[clause])

    for rows in [
        [verdict("F1", "F-S1")],
        [verdict("F1", "F-S1")] * 2,
        [verdict("F1", "F-S1"), verdict("F2", "D-S1")],
    ]:
        with pytest.raises(PolicyViolation):
            verify(src, actions, Verification(decisions=rows, reviewCases=[]))
