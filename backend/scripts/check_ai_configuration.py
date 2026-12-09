"""Report provider configuration presence only; never print credential values."""

import json
import os
from pathlib import Path

from dotenv import dotenv_values


def main():
    root = Path(__file__).parents[2]
    private = Path(os.environ["LOCALAPPDATA"]) / "GuildFlow/secrets"
    paths = [*root.glob(".env"), *root.glob(".env.*")]
    if private.exists():
        paths.extend(private.glob("*.env"))
    ai_config = Path(os.environ["LOCALAPPDATA"]) / "GuildFlow/ai/groq.env"
    if ai_config.exists():
        paths.append(ai_config)
    report = []
    for path in sorted(set(paths)):
        values = dotenv_values(path)
        keys = [key for key in ["GROQ_API_KEY", "GUILDFLOW_AI_API_KEY"] if values.get(key)]
        if keys or values.get("GUILDFLOW_AI_MODEL") or "ai" in path.name.casefold():
            report.append(
                {
                    "path": str(path),
                    "credentialConfigured": bool(keys),
                    "modelConfigured": bool(values.get("GUILDFLOW_AI_MODEL")),
                }
            )
    print(
        json.dumps(
            {
                "files": report,
                "processCredentialConfigured": bool(
                    os.getenv("GROQ_API_KEY") or os.getenv("GUILDFLOW_AI_API_KEY")
                ),
            }
        )
    )


if __name__ == "__main__":
    main()
