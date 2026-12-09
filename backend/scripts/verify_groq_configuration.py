"""Validate private Groq settings without revealing credentials or making API calls."""

import json
import os
from pathlib import Path

from app.core.config import Settings


def main():
    settings = Settings(_env_file=Path(os.environ["LOCALAPPDATA"]) / "GuildFlow/ai/groq.env")
    valid = (
        settings.ai_enabled
        and bool(settings.ai_api_key)
        and settings.ai_endpoint == "https://api.groq.com/openai/v1"
        and settings.ai_model == "openai/gpt-oss-120b"
        and settings.ai_request_interval_seconds >= 65
        and settings.ai_max_output_tokens <= 2000
        and settings.ai_max_input_tokens <= 24000
    )
    if not valid:
        raise SystemExit("GROQ_CONFIGURATION_MISMATCH; values suppressed")
    print(
        json.dumps(
            {
                "configurationValidated": True,
                "model": settings.ai_model,
                "intervalSeconds": settings.ai_request_interval_seconds,
                "maxCompletionTokens": settings.ai_max_output_tokens,
                "providerCalls": 0,
                "accountPlan": "Not verified by this local configuration check",
            }
        )
    )


if __name__ == "__main__":
    main()
