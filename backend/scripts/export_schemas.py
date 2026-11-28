import json
from pathlib import Path

from app.main import app
from app.protocol.schemas import Amount, EvidenceRecord

target = Path(__file__).resolve().parents[2] / "packages/shared"


def save(name: str, data: object) -> None:
    (target / name).write_text(
        json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )


save("openapi.json", app.openapi())
schemas = {model.__name__: model.model_json_schema() for model in (Amount, EvidenceRecord)}
save(
    "protocol.openapi.json",
    {
        "openapi": "3.1.0",
        "info": {"title": "GuildFlow protocol DTOs", "version": "0.0.0"},
        "paths": {},
        "components": {"schemas": schemas},
    },
)
