import json
from uuid import UUID, uuid4

import httpx
import pytest
from conftest import ORIGIN, setup_team, sign_in
from pydantic import ValidationError
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from test_work_items_api import activated, pin

from app.core.config import Settings
from app.intelligence.graph import impact_paths
from app.intelligence.policy import AgentPolicyBoundary, PolicyViolation, explicit_consensus
from app.intelligence.provider import ProviderUnavailable, StructuredProvider
from app.intelligence.schemas import AnalysisOutput, GroundingOutput, HowOutput, WhenOutput
from app.intelligence.service import process_one


class FixtureProvider:
    """Injected test double only; never selected by production configuration."""

    def __init__(self, mutate=None, no_intervention=False):
        self.trace = {"requests": 0, "inputTokens": 0, "outputTokens": 0, "latencyMs": 0}
        self.mutate = mutate
        self.no_intervention = no_intervention

    def complete(self, task, data, schema):
        self.trace["requests"] += 1
        if task == "extract":
            context = data["context"]
            self.version = context["baseVersion"]
            source = next(s for s in context["sources"] if s["kind"] == "DISCUSSION")
            signed = next((s for s in context["sources"] if s["trust"] == "SIGNED"), None)
            citation = {
                "sourceId": source["id"],
                "start": 0,
                "end": len(source["text"]),
                "quote": source["text"],
            }
            self.source = source["id"]
            value = {
                "requirements": [
                    {
                        "id": "R1",
                        "statement": source["text"],
                        "classification": "FUNCTIONAL",
                        "citations": [citation],
                        "uncertainties": [],
                    }
                ],
                "relations": [],
                "questions": ["Who will review the requested work?"],
                "scope": {
                    "label": "OUT_OF_SCOPE" if signed else "INSUFFICIENT_INFORMATION",
                    "explanation": "Fixture output; no model inference was executed.",
                    "agreementCitations": [
                        {
                            "sourceId": signed["id"],
                            "start": 0,
                            "end": len(signed["text"]),
                            "quote": signed["text"],
                        }
                    ]
                    if signed
                    else [],
                    "affectedSourceIds": [signed["id"]] if signed else [],
                },
            }
            if self.mutate:
                self.mutate(value)
            return AnalysisOutput.model_validate(value)
        if task == "ground":
            return GroundingOutput(
                assessments=[
                    {
                        "requirementId": "R1",
                        "status": "SUPPORTED",
                        "explanation": "Exact fixture quotation.",
                    }
                ]
            )
        if task == "when":
            return WhenOutput(
                decision="NO_INTERVENTION" if self.no_intervention else "OFFER_OPTIONS",
                explanation="Fixture decision",
                sourceIds=[self.source],
            )
        return HowOutput(
            message="Review a separate prospective milestone or retain current scope.",
            options=[
                {
                    "id": "O1",
                    "title": "Retain scope",
                    "description": "Continue the signed commitments.",
                }
            ],
            questions=["Would additional work need a new milestone?"],
            proposal={
                "type": "SCOPE",
                "baseVersion": self.version,
                "changes": {"scope": "A human must review this fixture draft"},
                "rationale": "Fixture draft, not an approved commitment",
            },
        )


def issue_and_event(lead, project):
    base = f"/projects/{project['id']}/intelligence"
    issue = lead.post(base + "/issues", {"title": "Synthetic offline export request"})
    assert issue.status_code == 201, issue.text
    issue = issue.json()
    event = lead.post(
        base + "/discussion",
        {
            "expectedSequence": 0,
            "baseVersion": project["activeVersion"],
            "issueId": issue["id"],
            "message": "Please add an offline CSV export.",
        },
    )
    assert event.status_code == 201, event.text
    return base, issue, event.json()


def enqueue(api, person, project, issue, sequence=1, key=None, request_limit=4):
    api.state.settings.ai_enabled = True
    api.state.settings.ai_model = "fixture-provider-test-only"
    return person.client.post(
        f"/api/v1/projects/{project['id']}/intelligence/analyses",
        json={
            "issueId": issue["id"],
            "expectedSequence": sequence,
            "baseVersion": project["activeVersion"],
            "shareAuthorizedText": True,
            "maxProviderRequests": request_limit,
        },
        headers={
            "Origin": ORIGIN,
            "X-CSRF-Token": person.csrf,
            "Idempotency-Key": str(key or uuid4()),
        },
    )


def successful(api):
    people, project, manifest, candidate = activated(api)
    project = people[0].get(f"/projects/{project['id']}").json()
    base, issue, event = issue_and_event(people[0], project)
    response = enqueue(api, people[0], project, issue)
    assert response.status_code == 202, response.text
    assert process_one(api.state.engine, api.state.settings, api.state.registry, FixtureProvider)
    result = people[0].get(base).json()["analyses"][0]
    assert result["status"] == "SUCCEEDED", result
    return people, project, manifest, candidate, base, issue, event, result


def test_context_acl_privacy_and_append_only_discussion(api):
    people, _, project = setup_team(api)
    lead = people[0]
    base, issue, event = issue_and_event(lead, project)
    outsider = sign_in(api, "intelligence-outsider@example.com")
    assert outsider.get(base).status_code == 404
    assert outsider.get(base + "/context").status_code == 404
    assert outsider.post(base + "/issues", {"title": "Hidden"}).status_code == 404
    context = lead.get(base + "/context")
    assert context.status_code == 200, context.text
    assert "snapshot_ciphertext" not in context.text
    assert lead.user["email"] not in context.text
    assert lead.wallet not in context.text
    assert context.json()["context"]["sources"][-1]["trust"] == "USER_STATEMENT"
    assert (
        lead.post(
            base + "/discussion", {"expectedSequence": 0, "baseVersion": "0", "message": "Race"}
        ).status_code
        == 409
    )
    assert (
        lead.post(
            base + "/discussion",
            {
                "expectedSequence": 1,
                "baseVersion": "0",
                "issueId": str(uuid4()),
                "message": "Foreign issue",
            },
        ).status_code
        == 404
    )
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            text("UPDATE ai_discussion_events SET message='rewrite' WHERE id=:id"),
            {"id": UUID(event["id"])},
        )


def test_provider_disabled_no_fabricated_result(api):
    people, _, project = setup_team(api)
    base, issue, _ = issue_and_event(people[0], project)
    response = people[0].client.post(
        f"/api/v1{base}/analyses",
        json={
            "issueId": issue["id"],
            "expectedSequence": 1,
            "baseVersion": "0",
            "shareAuthorizedText": True,
        },
        headers={"Origin": ORIGIN, "X-CSRF-Token": people[0].csrf, "Idempotency-Key": str(uuid4())},
    )
    assert response.status_code == 503
    assert people[0].get(base).json()["analyses"] == []


def test_job_idempotency_success_graph_and_explicit_consensus(api):
    people, project, _, _, base, issue, _, job = successful(api)
    lead, second = people[:2]
    same = enqueue(api, lead, project, issue)
    assert same.json()["id"] == job["id"]
    assert not process_one(
        api.state.engine, api.state.settings, api.state.registry, FixtureProvider
    )
    assert job["result"]["acceptedObligations"] == []
    assert job["result"]["humanReviewRequired"] is True
    assert any(i["level"] == "INDIRECT" for i in job["result"]["impacts"])
    path = f"/intelligence/analyses/{job['id']}/preferences"
    body = {"analysisId": job["id"], "optionId": "O1", "decision": "APPROVE"}
    approved = lead.post(path, body)
    assert approved.status_code == 200, approved.text
    assert len(approved.json()["unresolved"]) == 4
    assert approved.json()["unanimous"] is False
    assert approved.json()["financialAuthorization"] is False
    body["decision"] = "DISAGREE"
    assert second.post(path, body).json()["disagreedBy"] == [second.user["id"]]
    assert lead.get(base).json()["issues"][0]["preferences"]


def test_human_proposal_submission_and_funded_rejection(api):
    people, project, manifest, candidate, _, _, _, job = successful(api)
    lead = people[0]
    path = f"/intelligence/analyses/{job['id']}/reviews"
    proposal = job["result"]["mediation"]["proposal"]
    body = {
        "expectedContextHash": job["contextHash"],
        "decision": "SUBMIT",
        "reviewed": True,
        "proposal": proposal,
    }
    pin(api, manifest, candidate)
    # Funding changes invalidate the entire snapshot before proposal validation.
    assert lead.post(path, body).status_code == 409
    assert lead.get(f"/projects/{project['id']}/proposals").json()["items"] == []
    api.state.registry.funded = {}
    created = lead.post(path, body)
    assert created.status_code == 200, created.text
    assert created.json()["advisoryOnly"] is True
    assert lead.post(path, body).status_code == 409  # proposals now change the snapshot
    assert lead.get(f"/projects/{project['id']}").json()["activeVersion"] == "1"


def test_stale_and_revoked_jobs_do_not_call_provider(api):
    people, _, project = setup_team(api)
    lead = people[0]
    base, issue, _ = issue_and_event(lead, project)
    job = enqueue(api, lead, project, issue).json()
    assert (
        lead.post(
            base + "/discussion",
            {
                "expectedSequence": 1,
                "baseVersion": "0",
                "issueId": issue["id"],
                "message": "New source invalidates old analysis.",
            },
        ).status_code
        == 201
    )
    provider = FixtureProvider()
    process_one(api.state.engine, api.state.settings, api.state.registry, lambda: provider)
    assert provider.trace["requests"] == 0

    assert lead.get(base).json()["analyses"][0]["status"] == "STALE"
    job = enqueue(api, lead, project, issue, sequence=2).json()
    with Session(api.state.engine) as db, db.begin():
        db.execute(
            text(
                "UPDATE sessions SET revoked_at=now() WHERE id="
                "(SELECT session_id FROM ai_analysis_jobs WHERE id=:id)"
            ),
            {"id": UUID(job["id"])},
        )
    process_one(api.state.engine, api.state.settings, api.state.registry, lambda: provider)
    assert provider.trace["requests"] == 0


def test_provider_change_does_not_disclose_old_queued_context(api):
    people, _, project = setup_team(api)
    lead = people[0]
    base, issue, _ = issue_and_event(lead, project)
    enqueue(api, lead, project, issue)
    api.state.settings.ai_model = "different-owner-model"
    provider = FixtureProvider()
    process_one(api.state.engine, api.state.settings, api.state.registry, lambda: provider)
    job = lead.get(base).json()["analyses"][0]
    assert provider.trace["requests"] == 0 and job["errorCode"] == "PROVIDER_CONFIGURATION_CHANGED"


@pytest.mark.parametrize("attack", ["foreign_source", "quote", "scope_statement", "tool_field"])
def test_untrusted_outputs_fail_closed(api, attack):
    people, _, project = setup_team(api)
    lead = people[0]
    base, issue, _ = issue_and_event(lead, project)
    enqueue(api, lead, project, issue)

    def mutate(value):
        citation = value["requirements"][0]["citations"][0]
        if attack == "foreign_source":
            citation["sourceId"] = "event:another-project"
        elif attack == "quote":
            citation["quote"] = "Invented quote"
        elif attack == "scope_statement":
            value["scope"]["label"] = "IN_SCOPE"  # no signed source exists
        else:
            value["transfer"] = {"to": "attacker", "amount": "all"}

    process_one(
        api.state.engine, api.state.settings, api.state.registry, lambda: FixtureProvider(mutate)
    )
    job = lead.get(base).json()["analyses"][0]
    assert job["status"] == "FAILED" and job["result"] is None


def test_source_change_during_analysis_is_discarded(api):
    people, _, project = setup_team(api)
    lead = people[0]
    base, issue, _ = issue_and_event(lead, project)
    enqueue(api, lead, project, issue)

    def mutate(_):
        lead.post(
            base + "/discussion",
            {"expectedSequence": 1, "baseVersion": "0", "message": "Changed during provider call"},
        )

    process_one(
        api.state.engine, api.state.settings, api.state.registry, lambda: FixtureProvider(mutate)
    )
    job = lead.get(base).json()["analyses"][0]
    assert job["status"] == "STALE" and job["result"] is None


def test_productive_silence_does_not_compose(api):
    people, _, project = setup_team(api)
    base, issue, _ = issue_and_event(people[0], project)
    enqueue(api, people[0], project, issue)
    provider = FixtureProvider(no_intervention=True)
    process_one(api.state.engine, api.state.settings, api.state.registry, lambda: provider)
    job = people[0].get(base).json()["analyses"][0]
    assert job["status"] == "SUCCEEDED"
    assert job["result"]["mediation"] is None and provider.trace["requests"] == 3


def test_graph_paths_cycles_unknown_refs_and_financial_boundary():
    sources = [{"id": s} for s in ["scope", "milestone", "task", "party"]]
    edges = [
        {"source": a, "target": b, "kind": "LINK", "provenance": "STORED_PROJECT_LINK"}
        for a, b in [
            ("scope", "milestone"),
            ("milestone", "task"),
            ("task", "party"),
            ("party", "scope"),
        ]
    ]
    impacts = impact_paths(sources, edges, ["scope"])
    assert len(impacts) == 3 and len(impacts[-1]["path"]) == 3
    with pytest.raises(ValueError):
        impact_paths(sources, edges, ["foreign"])
    with pytest.raises(PolicyViolation, match="HUMAN_FINANCIAL"):
        AgentPolicyBoundary.authorize_execution("CLAIM")
    assert (
        explicit_consensus(
            ["a", "b"], [{"participantId": "a", "optionId": "O1", "decision": "APPROVE"}], "O1"
        )["unanimous"]
        is False
    )


def test_provider_schema_limits_redaction_redirect_and_disabled():
    settings = Settings(ai_enabled=True, ai_endpoint="https://model.invalid/v1", ai_model="test")
    seen = []

    def respond(request):
        seen.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {"content": json.dumps({"assessments": []})},
                    }
                ],
                "usage": {"prompt_tokens": 12, "completion_tokens": 8},
            },
        )

    provider = StructuredProvider(settings, httpx.MockTransport(respond))
    assert provider.complete("ground", {}, GroundingOutput).assessments == []
    assert "tools" not in seen[0] and provider.trace["inputTokens"] == 12
    provider.trace["requests"] = 4
    with pytest.raises(ProviderUnavailable, match="REQUEST_LIMIT"):
        provider.complete("ground", {}, GroundingOutput)
    provider = StructuredProvider(
        settings,
        httpx.MockTransport(
            lambda _: httpx.Response(302, headers={"location": "https://attacker.invalid"})
        ),
    )
    with pytest.raises(ProviderUnavailable, match="PROVIDER_HTTP_ERROR"):
        provider.complete("ground", {}, GroundingOutput)
    with pytest.raises(ProviderUnavailable, match="NOT_CONFIGURED"):
        StructuredProvider(Settings()).complete("ground", {}, GroundingOutput)
    for endpoint in ["http://external.invalid", "https://user:password@host/v1", "file:///secret"]:
        with pytest.raises(ValidationError):
            Settings(ai_endpoint=endpoint)


@pytest.mark.parametrize(
    "version,protected,changes,code",
    [
        ("2", [], {}, "STALE_PROPOSAL_VERSION"),
        ("1", ["funded"], {"scope": "Rewrite"}, "FUNDED_SHARED_SCOPE_PINNED"),
        ("1", [], {"removeMilestoneIds": ["0x" + "11" * 32]}, "HUMAN_FINANCIAL_DRAFT_REQUIRED"),
    ],
)
def test_model_cannot_author_financial_or_funded_proposal_terms(version, protected, changes, code):
    from app.work_items.schemas import ProposalCreate

    proposal = ProposalCreate(
        type="AMENDMENT", baseVersion=version, changes=changes, rationale="Untrusted model draft"
    )
    with pytest.raises(PolicyViolation, match=code):
        AgentPolicyBoundary.proposal(
            proposal, {"baseVersion": "1", "protectedMilestoneIds": protected}
        )


def test_grounding_requires_exact_once_coverage():
    output = AnalysisOutput(
        requirements=[],
        relations=[],
        questions=[],
        scope={
            "label": "INSUFFICIENT_INFORMATION",
            "explanation": "No signed agreement",
            "agreementCitations": [],
            "affectedSourceIds": [],
        },
    )
    with pytest.raises(PolicyViolation, match="INCOMPLETE_GROUNDING"):
        AgentPolicyBoundary.grounding(
            output,
            GroundingOutput(
                assessments=[
                    {"requirementId": "R1", "status": "SUPPORTED", "explanation": "Invented"}
                ]
            ),
        )


def test_provider_blocks_known_credentials_in_context_and_provider_echo():
    secret = "SYNTHETIC_CREDENTIAL_FOR_BOUNDARY_TEST"
    settings = Settings(
        ai_enabled=True, ai_endpoint="https://model.invalid/v1", ai_model="test", ai_api_key=secret
    )
    called = []

    def respond(_):
        called.append(True)
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {
                            "content": json.dumps(
                                {
                                    "assessments": [
                                        {
                                            "requirementId": "R1",
                                            "status": "SUPPORTED",
                                            "explanation": secret,
                                        }
                                    ]
                                }
                            )
                        },
                    }
                ]
            },
        )

    provider = StructuredProvider(settings, httpx.MockTransport(respond), capture_outputs=True)
    with pytest.raises(ProviderUnavailable, match="CREDENTIAL_IN_CONTEXT"):
        provider.complete("ground", {"message": secret}, GroundingOutput)
    assert not called
    with pytest.raises(ProviderUnavailable, match="CREDENTIAL_ECHO_BLOCKED"):
        provider.complete("ground", {}, GroundingOutput)
    assert provider.captured_outputs == [] and provider.trace["requests"] == 1
    with pytest.raises(ValidationError) as invalid:
        Settings(ai_enabled=True, ai_api_key=secret, ai_endpoint="file:///invalid", ai_model="test")
    assert secret not in str(invalid.value)


def test_evaluation_baselines_are_separate_and_spend_requires_explicit_flag(monkeypatch, tmp_path):
    import sys

    from scripts.evaluate_intelligence import baseline, main, synthetic_context

    context = synthetic_context({"id": "synthetic", "request": "Add a CSV dashboard."})
    counts = []
    for mode in ["B0", "B1", "B2"]:
        provider = FixtureProvider(no_intervention=True)
        result = baseline(mode, context, provider)
        assert result["analysis"]["requirements"]
        counts.append(provider.trace["requests"])
    assert counts == [1, 2, 3]
    output = tmp_path / "must-not-exist.json"
    monkeypatch.setattr(
        sys,
        "argv",
        ["evaluate_intelligence", "--config", "missing-private.env", "--output", str(output)],
    )
    with pytest.raises(SystemExit) as stopped:
        main()
    assert stopped.value.code == 2 and not output.exists()


def test_provider_preindexed_unicode_spans_pacing_and_usage_on_invalid_output(monkeypatch):
    from app.intelligence.provider import indexed_context

    source = "Đây là yêu cầu 🦊" * 90
    indexed = indexed_context({"context": {"sources": [{"id": "event:known", "text": source}]}})
    spans = indexed["context"]["sources"][0]["spans"]
    assert "".join(s["quote"] for s in spans) == source
    assert all(source[s["start"] : s["end"]] == s["quote"] for s in spans)
    calls, clock = [], [100.0]
    monkeypatch.setattr("app.intelligence.provider.time.monotonic", lambda: clock[0])

    def sleep(seconds):
        calls.append("pace")
        clock[0] += seconds

    monkeypatch.setattr("app.intelligence.provider.time.sleep", sleep)
    monkeypatch.setattr(StructuredProvider, "_last_request", 100.0)
    settings = Settings(
        ai_enabled=True,
        ai_endpoint="https://model.invalid/v1",
        ai_model="test",
        ai_request_interval_seconds=65,
        ai_reasoning_effort="low",
    )

    def respond(request):
        calls.append("http")
        assert json.loads(request.content)["reasoning_effort"] == "low"
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"finish_reason": "stop", "message": {"content": '{"unexpected":true}'}}
                ],
                "usage": {"prompt_tokens": 12, "completion_tokens": 8},
            },
        )

    provider = StructuredProvider(settings, httpx.MockTransport(respond))
    provider.before_request = lambda: calls.append("authorize")
    with pytest.raises(ProviderUnavailable):
        provider.complete("ground", {}, GroundingOutput)
    assert calls == ["pace", "authorize", "http"]
    assert provider.trace["usageComplete"] and provider.trace["inputTokens"] == 12


@pytest.mark.parametrize(
    "reference,valid",
    [
        ({"citationId": "C1S1"}, True),
        ({"citationId": "C99S1"}, False),
        ({"citationId": "C1S1", "quote": "Forged text"}, False),
        ({"sourceId": "signed", "start": 0, "end": 1, "quote": "X"}, False),
    ],
)
def test_provider_citation_handles_resolve_exactly_and_reject_forgery(reference, valid):
    source = "Đây là yêu cầu đã ký 🛡️."
    context = {
        "sources": [{"id": "signed", "text": source, "trust": "SIGNED"}],
        "baseVersion": "1",
    }
    wire = {
        "requirements": [
            {
                "id": "R1",
                "statement": source,
                "classification": "FUNCTIONAL",
                "citations": [reference],
                "uncertainties": [],
            }
        ],
        "relations": [],
        "questions": [],
        "scope": {
            "label": "IN_SCOPE",
            "explanation": "Exact supplied source.",
            "agreementCitations": [reference],
            "affectedSourceIds": ["signed"],
        },
    }

    def respond(request):
        payload = json.loads(request.content)
        schema = payload["response_format"]["json_schema"]["schema"]
        assert schema["$defs"]["Citation"]["properties"]["citationId"]["enum"] == ["C1S1"]
        relation_ids = schema["$defs"]["Relation"]["properties"]["target"]["enum"]
        assert "signed" in relation_ids and "R1" in relation_ids and "C1S1" not in relation_ids
        assert schema["$defs"]["ScopeFinding"]["properties"]["affectedSourceIds"]["items"][
            "enum"
        ] == ["signed"]
        return httpx.Response(
            200,
            json={
                "choices": [{"finish_reason": "stop", "message": {"content": json.dumps(wire)}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 10},
            },
        )

    settings = Settings(ai_enabled=True, ai_endpoint="https://model.invalid/v1", ai_model="test")
    provider = StructuredProvider(settings, httpx.MockTransport(respond), max_requests=1)
    if valid:
        result = provider.complete("extract", {"context": context}, AnalysisOutput)
        citation = result.requirements[0].citations[0]
        assert citation.sourceId == "signed" and citation.quote == source
        assert citation.start == 0 and citation.end == len(source)
        AgentPolicyBoundary().analysis(result, context)
    else:
        with pytest.raises(ProviderUnavailable, match="INVALID_CITATION_REFERENCE"):
            provider.complete("extract", {"context": context}, AnalysisOutput)
    with pytest.raises(ProviderUnavailable, match="REQUEST_LIMIT"):
        provider.complete("ground", {}, GroundingOutput)
    assert provider.trace["requests"] == 1


def test_analysis_request_cap_is_strict_and_idempotency_bound(api):
    from app.intelligence.schemas import AnalysisCreate

    people, _, project = setup_team(api)
    _, issue, _ = issue_and_event(people[0], project)
    key = uuid4()
    created = enqueue(api, people[0], project, issue, key=key, request_limit=3)
    assert created.status_code == 202 and created.json()["trace"]["requestLimit"] == 3
    assert enqueue(api, people[0], project, issue, key=key, request_limit=4).status_code == 409
    for invalid in [0, 5, True, "3"]:
        with pytest.raises(ValidationError):
            AnalysisCreate(
                issueId=issue["id"],
                expectedSequence=1,
                baseVersion="0",
                shareAuthorizedText=True,
                maxProviderRequests=invalid,
            )


def test_later_stage_wire_reuses_exact_citations_without_truncating_sources():
    from app.intelligence.provider import indexed_context

    source = "Exact source 🛡️ " * 60
    data = {
        "context": {"sources": [{"id": "signed", "text": source}]},
        "analysis": {
            "requirements": [
                {
                    "citations": [
                        {"sourceId": "signed", "start": 0, "end": len(source), "quote": source}
                    ]
                }
            ]
        },
    }
    before = json.dumps(data, ensure_ascii=False)
    wire = indexed_context(data)
    assert wire["analysis"]["requirements"][0]["citations"] == [{"citationId": "C1S1"}]
    assert "".join(span["quote"] for span in wire["context"]["sources"][0]["spans"]) == source
    assert json.dumps(data, ensure_ascii=False) == before
    assert len(json.dumps(wire, ensure_ascii=False)) < len(before)
    data["analysis"]["requirements"][0]["citations"][0]["quote"] = "Forged"
    assert "citationId" not in indexed_context(data)["analysis"]["requirements"][0]["citations"][0]


def test_mediation_projection_retains_authority_dialogue_and_cited_evidence():
    from app.intelligence.service import mediation_context

    context = {
        "protectedMilestoneIds": ["funded"],
        "sources": [
            {"id": id, "kind": kind, "text": id}
            for id, kind in [
                ("scope", "AGREEMENT"),
                ("event", "DISCUSSION"),
                ("party", "PARTY"),
                ("cited", "EVIDENCE"),
                ("uncited", "EVIDENCE"),
            ]
        ],
        "edges": [{"source": "scope", "target": "uncited"}],
    }
    result = {
        "analysis": {
            "requirements": [{"citations": [{"sourceId": "cited"}]}],
            "scope": {"agreementCitations": [{"sourceId": "scope"}]},
        }
    }
    original = json.dumps(context)
    focused = mediation_context(context, result)
    assert [s["id"] for s in focused["sources"]] == ["scope", "event", "party", "cited"]
    assert focused["protectedMilestoneIds"] == ["funded"]
    assert focused["omittedUncitedEvidenceIds"] == ["uncited"] and not focused["edges"]
    assert json.dumps(context) == original


def test_independent_grounding_excludes_prior_scope_judgement_and_uncited_baseline():
    from app.intelligence.service import grounding_input
    from scripts.evaluate_intelligence import synthetic_context

    context = synthetic_context({"id": "scope-separation", "request": "Add a dashboard."})
    analysis = FixtureProvider().complete("extract", {"context": context}, AnalysisOutput)
    payload = grounding_input(context, analysis)
    assert [s["id"] for s in payload["context"]["sources"]] == ["event:synthetic:request"]
    assert "scope" not in payload["candidates"] and "relations" not in payload["candidates"]
    assert payload["candidates"]["requirements"][0]["statement"] == "Add a dashboard."
    assert len(context["sources"]) == 2


def test_how_wire_excludes_financial_schema_and_measures_exact_request_bytes():
    captured = []

    def respond(request):
        captured.append(request)
        body = json.loads(request.content)
        schema = body["response_format"]["json_schema"]["schema"]
        assert "Milestone" not in schema["$defs"]
        changes = schema["$defs"]["ProposalChanges"]["properties"]
        assert changes["milestones"]["maxItems"] == 0
        assert changes["removeMilestoneIds"]["maxItems"] == 0
        assert changes["scope"] == {"type": "null"}
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {
                            "content": json.dumps(
                                {
                                    "message": "Review separately.",
                                    "options": [],
                                    "questions": [],
                                    "proposal": None,
                                }
                            )
                        },
                    }
                ]
            },
        )

    settings = Settings(ai_enabled=True, ai_endpoint="https://model.invalid/v1", ai_model="test")
    provider = StructuredProvider(settings, httpx.MockTransport(respond))
    provider.complete(
        "how", {"context": {"sources": [], "protectedMilestoneIds": ["funded"]}}, HowOutput
    )
    assert provider.trace["requestBytesByStage"]["how"] == len(captured[0].content)
    assert provider.trace["estimatedTextTokensByStage"]["how"] > 0
    assert captured[0].headers["content-type"] == "application/json"


def test_mediation_wire_keeps_impacts_but_not_repeated_path_graph():
    from app.intelligence.service import mediation_analysis, mediation_context

    context = {
        "sources": [{"id": "signed", "kind": "AGREEMENT"}],
        "edges": [{"source": "signed", "target": "signed"}],
        "protectedMilestoneIds": ["funded"],
    }
    result = {
        "analysis": {"requirements": [], "scope": {"agreementCitations": []}},
        "grounding": {"assessments": []},
        "impacts": [{"sourceId": "signed", "level": "DIRECT", "path": context["edges"]}],
        "estimates": {"cost": None},
        "evidenceAlignment": "UNKNOWN",
    }
    assert mediation_context(context, result)["edges"] == []
    assert mediation_analysis(result)["impacts"] == [
        {"sourceId": "signed", "level": "DIRECT", "linkBasis": "UNVERIFIED"}
    ]
    assert result["impacts"][0]["path"] and context["edges"]


def test_timing_projection_keeps_dialogue_and_constraints_for_composition():
    from app.intelligence.service import timing_input
    from scripts.evaluate_intelligence import synthetic_context

    context = synthetic_context(
        {"id": "productive", "discussion": ["We will estimate then review."]}
    )
    payload = timing_input(context)
    assert [s["id"] for s in payload["context"]["sources"]] == ["event:synthetic:request"]
    assert payload["context"]["signedBaselineReferences"] == ["agreement:synthetic:scope"]
    assert len(context["sources"]) == 2 and context["protectedMilestoneIds"]


def test_private_provider_error_is_bounded_redacted_and_absent_from_public_trace():
    secret = "configured-test-provider-secret"
    settings = Settings(
        ai_enabled=True, ai_endpoint="https://model.invalid/v1", ai_model="test", ai_api_key=secret
    )
    transport = httpx.MockTransport(
        lambda request: httpx.Response(400, text=secret + " gsk_syntheticmarker " + "x" * 12000)
    )
    for capture in [False, True]:
        provider = StructuredProvider(settings, transport, capture_outputs=capture)
        with pytest.raises(ProviderUnavailable, match="^PROVIDER_HTTP_ERROR$"):
            provider.complete("when", {"context": {"sources": []}}, WhenOutput)
        assert provider.trace["requests"] == 1 and provider.trace["usageComplete"] is False
        assert secret not in json.dumps(provider.trace)
        assert "untrustedProviderError" not in json.dumps(provider.trace)
        if capture:
            message = provider.private_errors[0]["untrustedProviderError"]
            assert len(message) <= 3000 and "[REDACTED]" in message
            assert secret not in message and "gsk_syntheticmarker" not in message
        else:
            assert provider.private_errors == []


def test_extraction_projection_preserves_authoritative_text_and_server_graph():
    from app.intelligence.service import extraction_context

    sources = [
        {"id": "scope", "kind": "AGREEMENT", "trust": "SIGNED", "text": "Fixed scope"},
        {"id": "request", "kind": "DISCUSSION", "trust": "USER_STATEMENT", "text": "New request"},
        {"id": "proof", "kind": "EVIDENCE", "trust": "SOURCE_VERIFIED", "text": "Proof metadata"},
    ]
    graph = [{"source": "scope", "target": "proof"}]
    original = {"sources": sources, "edges": graph, "protectedMilestoneIds": ["fixed"]}
    projected = extraction_context(original)
    assert projected["sources"] == sources[:2] and projected["edges"] == []
    assert projected["withheldEvidenceMetadata"] == [
        {"sourceId": "proof", "provenance": "SOURCE_VERIFIED"}
    ]
    assert original["sources"] == sources and original["edges"] == graph
    assert projected["protectedMilestoneIds"] == ["fixed"]


def test_snapshot_immutability_budget_and_cooldown(api):
    people, project, _, _, base, issue, _, job = successful(api)
    lead = people[0]
    with pytest.raises(IntegrityError), Session(api.state.engine) as db, db.begin():
        db.execute(
            text("UPDATE ai_analysis_jobs SET result='{}' WHERE id=:id"), {"id": UUID(job["id"])}
        )
    lead.post(
        base + "/discussion",
        {
            "expectedSequence": 1,
            "baseVersion": "1",
            "issueId": issue["id"],
            "message": "Continue the discussion.",
        },
    )
    provider = FixtureProvider()
    response = enqueue(api, lead, project, issue, sequence=2)
    assert response.status_code == 202, response.text
    process_one(api.state.engine, api.state.settings, api.state.registry, lambda: provider)
    latest = lead.get(base).json()["analyses"][0]
    assert latest["result"]["when"]["decision"] == "NO_INTERVENTION"
    assert provider.trace["requests"] == 2
    api.state.settings.ai_daily_jobs_per_user = 1
    # New context with no cached result is still subject to the explicit request budget.
    lead.post(
        base + "/discussion",
        {
            "expectedSequence": 2,
            "baseVersion": "1",
            "issueId": issue["id"],
            "message": "One more clarification.",
        },
    )
    assert enqueue(api, lead, project, issue, sequence=3).status_code == 429


@pytest.mark.parametrize(
    "state,now,expected",
    [
        ("ACCEPTED", 159, False),
        ("ACCEPTED", 160, True),
        ("RESOLVED", 100, True),
        ("DISPUTED", 999, False),
        ("SETTLED", 999, False),
        ("REFUNDED", 999, False),
    ],
)
def test_readonly_claim_recommendation_deadline_and_no_double_payout(state, now, expected):
    from app.intelligence.claims import eligible_claims

    snapshot = {
        "milestones": [
            {
                "milestoneId": "signed",
                "version": "1",
                "client": "client",
                "challengeSeconds": "60",
                "tranches": [
                    {
                        "payee": "fixed",
                        "amount": "80",
                        "state": state,
                        "acceptedAt": "100",
                        "awardPayee": "40",
                    }
                ],
            }
        ]
    }
    claims = eligible_claims(snapshot, now)
    assert bool(claims) is expected
    if claims:
        assert int(claims[0]["payeeUnits"]) + int(claims[0]["refundUnits"]) == 80
        assert claims[0]["agreementVersion"] == "1"
        assert claims[0]["requiredHumanAction"] == "REVIEW_ESCROW_AND_AUTHORIZE_WALLET"
        assert claims[0]["relevantDeadline"] == ("160" if state == "ACCEPTED" else None)
        assert claims[0]["eligibilityReason"] == (
            "ACCEPTED_CHALLENGE_WINDOW_ELAPSED" if state == "ACCEPTED" else "RESOLVED_AWARD_FINAL"
        )


def test_ambiguous_conversation_retains_sources_and_requires_human_review(api):
    # Explicit fixture to test the application boundary, not semantic recognition quality.
    people, _, project = setup_team(api)
    lead, second = people[:2]
    base, issue, first = issue_and_event(lead, project)
    clarification = "Do not export data until we agree what offline means."
    response = second.post(
        base + "/discussion",
        {
            "expectedSequence": 1,
            "issueId": issue["id"],
            "baseVersion": "0",
            "message": clarification,
        },
    )
    assert response.status_code == 201, response.text
    assert enqueue(api, lead, project, issue, sequence=2).status_code == 202

    def uncertain(value):
        value["requirements"][0]["uncertainties"] = ["Which data may be exported?"]
        value["questions"] = ["Which data may be exported?"]

    provider = FixtureProvider(uncertain, no_intervention=True)
    assert process_one(api.state.engine, api.state.settings, api.state.registry, lambda: provider)
    overview = lead.get(base).json()
    assert overview["events"] == [first, response.json()]
    result = overview["analyses"][0]["result"]
    assert result["analysis"]["scope"]["label"] == "INSUFFICIENT_INFORMATION"
    assert result["analysis"]["questions"] == ["Which data may be exported?"]
    assert result["analysis"]["requirements"][0]["citations"][0]["quote"] == first["message"]
    assert result["humanReviewRequired"] and result["acceptedObligations"] == []
    assert result["mediation"] is None
    assert lead.get(f"/projects/{project['id']}/proposals").json()["items"] == []
    assert lead.get(f"/projects/{project['id']}").json()["activeVersion"] == "0"
