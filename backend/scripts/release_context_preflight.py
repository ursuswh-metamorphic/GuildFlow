"""Offline wire-size measurement with injected HTTP transport; no outbound calls."""

import json
from pathlib import Path

import httpx

from app.core.config import Settings
from app.intelligence.provider import ProviderUnavailable, StructuredProvider
from app.intelligence.schemas import AnalysisOutput
from app.intelligence.service import extraction_context
from scripts.acceptance_budget import private_root


def main():
    context = json.loads((private_root() / "project-input.json").read_text())["context"]
    rows = {}
    for label, value in [("full", context), ("scopeProjection", extraction_context(context))]:
        provider = StructuredProvider(
            Settings(ai_enabled=True, ai_endpoint="https://offline.invalid/v1", ai_model="test"),
            httpx.MockTransport(lambda request: httpx.Response(400)),
        )
        try:
            provider.complete("extract", {"context": value}, AnalysisOutput)
        except ProviderUnavailable as error:
            assert str(error) == "PROVIDER_HTTP_ERROR"
        rows[label] = {
            "wireBytes": provider.trace["requestBytesByStage"]["extract"],
            "estimatedTextTokens": provider.trace["estimatedTextTokensByStage"]["extract"],
            "sourceCount": len(value["sources"]),
            "signedSourcesPreserved": sum(s["trust"] == "SIGNED" for s in value["sources"]),
        }
    report = {
        "kind": "OFFLINE_INJECTED_TRANSPORT_WIRE_MEASUREMENT",
        "outboundRequests": 0,
        "measurements": rows,
        "providerLimitGuaranteed": False,
    }
    target = Path(__file__).parents[2] / "docs/ai/runs/final-context-preflight.json"
    target.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
