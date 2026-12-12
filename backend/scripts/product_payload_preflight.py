"""Measure a current authorized project's wire payloads using explicit offline doubles.

No model request, analysis job, human preference, proposal or transaction is made.
The hypothetical one-candidate mediation branch is sizing evidence, not AI acceptance.
"""

import json
from pathlib import Path

import httpx

from app.core.config import Settings
from app.intelligence.provider import StructuredProvider, citation_catalog
from app.intelligence.service import extraction_context, run_analysis
from scripts.operator_http import synthetic_session
from scripts.release_project_acceptance import ISSUE, PREFIX


def main():
    with synthetic_session("aevum-client-1cd15772413e@example.com") as (client, _):
        response = client.get(PREFIX + "/intelligence/context", params={"issueId": ISSUE})
        if response.status_code != 200:
            raise RuntimeError("AUTHENTICATED_CONTEXT_UNAVAILABLE")
        snapshot = response.json()
    context = snapshot["context"]
    catalog = citation_catalog({"context": extraction_context(context)})
    request = next(s for s in context["sources"] if s["kind"] == "DISCUSSION")
    signed = next(s for s in context["sources"] if s["trust"] == "SIGNED")

    def handle(source):
        return next(k for k, v in catalog.items() if v["sourceId"] == source["id"])

    fixtures = {
        "AnalysisOutput": {
            "requirements": [
                {
                    "id": "R1",
                    "statement": request["text"],
                    "classification": "FUNCTIONAL",
                    "citations": [{"citationId": handle(request)}],
                    "uncertainties": [],
                }
            ],
            "relations": [],
            "questions": [],
            "scope": {
                "label": "OUT_OF_SCOPE",
                "explanation": "Sizing fixture, not model output.",
                "agreementCitations": [{"citationId": handle(signed)}],
                "affectedSourceIds": [signed["id"]],
            },
        },
        "GroundingOutput": {
            "assessments": [
                {
                    "requirementId": "R1",
                    "status": "SUPPORTED",
                    "explanation": "Sizing fixture only.",
                }
            ]
        },
        "WhenOutput": {
            "decision": "OFFER_OPTIONS",
            "explanation": "Sizing fixture only.",
            "sourceIds": [request["id"]],
        },
        "HowOutput": {
            "message": "Compare prospective new work with deferring the request.",
            "options": [],
            "questions": [],
            "proposal": None,
        },
    }
    requests = []

    def respond(request):
        body = json.loads(request.content)
        requests.append(body["response_format"]["json_schema"]["name"])
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {
                            "content": json.dumps(
                                fixtures[body["response_format"]["json_schema"]["name"]]
                            )
                        },
                    }
                ]
            },
        )

    provider = StructuredProvider(
        Settings(
            ai_enabled=True,
            ai_endpoint="https://api.groq.com/openai/v1",
            ai_model="openai/gpt-oss-120b",
            ai_max_output_tokens=2000,
            ai_reasoning_effort="low",
            ai_max_request_bytes=24576,
            ai_estimated_request_token_budget=7200,
        ),
        httpx.MockTransport(respond),
    )
    run_analysis(context, provider)
    report = {
        "kind": "OFFLINE_TRANSPORT_PAYLOAD_SIZING_NOT_MODEL_ACCEPTANCE",
        "contextHash": snapshot["contextHash"],
        "sourceCount": len(context["sources"]),
        "signedSourceCount": sum(s["trust"] == "SIGNED" for s in context["sources"]),
        "assumption": "One full discussion-text candidate and a forced mediation branch; "
        "actual generated size can differ and must be checked per call",
        "mockRequests": len(requests),
        "outboundModelRequests": 0,
        "parts": provider.trace["requestPartsByStage"],
        "financialMutations": 0,
    }
    target = Path(__file__).parents[2] / "docs/testing/product-payload-preflight.json"
    target.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
