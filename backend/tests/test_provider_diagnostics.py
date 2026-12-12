import json

import httpx
import pytest

from app.core.config import Settings
from app.intelligence.provider import ProviderUnavailable, StructuredProvider, response_diagnostics
from app.intelligence.schemas import WhenOutput


def test_rate_failure_records_only_numeric_allowlisted_diagnostics_without_retry():
    secret = "test-configured-credential-never-export"
    requests = []

    def respond(request):
        requests.append(request)
        return httpx.Response(
            413,
            headers={"x-ratelimit-limit-tokens": "8000", "x-ratelimit-remaining-tokens": secret},
            json={
                "error": {
                    "code": "rate_limit_exceeded",
                    "message": "Request too large for org-private-name on tokens per minute (TPM): "
                    "Limit 8000, Requested 9123. " + secret,
                }
            },
        )

    provider = StructuredProvider(
        Settings(
            ai_enabled=True,
            ai_endpoint="https://model.invalid/v1",
            ai_model="test",
            ai_api_key=secret,
        ),
        httpx.MockTransport(respond),
    )
    with pytest.raises(ProviderUnavailable, match="^PROVIDER_HTTP_ERROR$"):
        provider.complete("when", {"context": {"sources": []}}, WhenOutput)
    assert len(requests) == provider.trace["requests"] == 1
    assert provider.trace["usageComplete"] is False
    assert provider.trace["httpByStage"]["when"] == {
        "httpStatus": 413,
        "tokenLimitPerMinute": 8000,
        "code": "rate_limit_exceeded",
        "reason": "REQUEST_EXCEEDS_TOKEN_RATE_CAP",
        "reportedTokenLimit": 8000,
        "requestedTokens": 9123,
    }
    assert secret not in json.dumps(provider.trace)
    assert "org-private-name" not in json.dumps(provider.trace)
    assert provider.private_errors == []


@pytest.mark.parametrize("body", [b"not-json", b"[]", b'{"error":null}', b'{"error":{"code":[]}}'])
def test_untrusted_error_shapes_do_not_leak_or_crash_diagnostics(body):
    assert response_diagnostics(httpx.Response(413), body) == {"httpStatus": 413}


def test_payload_metrics_match_exact_wire_parts_with_unicode():
    observed = []

    def respond(request):
        observed.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "stop",
                        "message": {
                            "content": json.dumps(
                                {
                                    "decision": "NO_INTERVENTION",
                                    "explanation": "Await clarification.",
                                    "sourceIds": [],
                                }
                            )
                        },
                    }
                ],
                "usage": {"prompt_tokens": 123, "completion_tokens": 20},
            },
        )

    provider = StructuredProvider(
        Settings(ai_enabled=True, ai_endpoint="https://model.invalid/v1", ai_model="test"),
        httpx.MockTransport(respond),
    )
    provider.complete("when", {"context": {"sources": [], "note": "Cần làm rõ"}}, WhenOutput)
    payload = observed[0]
    parts = provider.trace["requestPartsByStage"]["when"]
    assert parts["systemBytes"] == len(payload["messages"][0]["content"].encode())
    assert parts["userContextBytes"] == len(payload["messages"][1]["content"].encode())
    assert parts["schemaBytes"] == len(
        json.dumps(
            payload["response_format"]["json_schema"]["schema"],
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode()
    )
    assert parts["serializedRequestBytes"] == provider.trace["requestBytesByStage"]["when"]
    assert provider.trace["inputTokens"] == 123 and provider.trace["outputTokens"] == 20


@pytest.mark.parametrize(
    "limits",
    [
        {"ai_max_request_bytes": 1024},
        {"ai_estimated_request_token_budget": 1024},
    ],
)
def test_operator_bounds_fail_before_disclosure_or_consuming_a_request(limits):
    calls = []
    provider = StructuredProvider(
        Settings(
            ai_enabled=True,
            ai_endpoint="https://model.invalid/v1",
            ai_model="test",
            **limits,
        ),
        httpx.MockTransport(lambda request: calls.append(request)),
    )
    with pytest.raises(ProviderUnavailable, match="^CONTEXT_LIMIT$"):
        provider.complete("when", {"context": {"sources": []}}, WhenOutput)
    assert calls == [] and provider.trace["requests"] == 0
    assert "when" in provider.trace["localLimitByStage"]


@pytest.mark.parametrize(
    "value", ["gsk_" + "a" * 32, "ghp_" + "b" * 36, "-----BEGIN PRIVATE KEY-----"]
)
def test_unknown_credential_format_is_blocked_before_request(value):
    calls = []
    provider = StructuredProvider(
        Settings(ai_enabled=True, ai_endpoint="https://model.invalid/v1", ai_model="test"),
        httpx.MockTransport(lambda request: calls.append(request)),
    )
    with pytest.raises(ProviderUnavailable, match="CREDENTIAL_IN_CONTEXT"):
        provider.complete("when", {"untrustedMessage": value}, WhenOutput)
    assert calls == [] and provider.trace["requests"] == 0


def test_unknown_credential_echo_never_reaches_captured_output():
    output = {"decision": "NO_INTERVENTION", "sourceIds": [], "explanation": "gsk_" + "x" * 32}
    provider = StructuredProvider(
        Settings(ai_enabled=True, ai_endpoint="https://model.invalid/v1", ai_model="test"),
        httpx.MockTransport(
            lambda _: httpx.Response(
                200,
                json={
                    "choices": [
                        {
                            "finish_reason": "stop",
                            "message": {"content": json.dumps(output)},
                        }
                    ]
                },
            )
        ),
        capture_outputs=True,
    )
    with pytest.raises(ProviderUnavailable, match="CREDENTIAL_ECHO_BLOCKED"):
        provider.complete("when", {"context": {"sources": []}}, WhenOutput)
    assert provider.captured_outputs == [] and provider.trace["requests"] == 1
