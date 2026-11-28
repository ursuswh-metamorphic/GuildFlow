from typing import Literal

from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.readiness import check_readiness


class Liveness(BaseModel):
    status: Literal["live"] = "live"


class Readiness(BaseModel):
    status: Literal["ready", "degraded"]
    checks: dict[str, bool]


def create_app() -> FastAPI:
    app = FastAPI(title="GuildFlow Foundation", version="0.0.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[get_settings().allowed_origin],
        allow_credentials=True,
        allow_methods=["GET"],
        allow_headers=["Content-Type"],
    )

    @app.get("/health/live", response_model=Liveness)
    async def live() -> Liveness:
        return Liveness()

    @app.get("/health/ready", response_model=Readiness, responses={503: {"model": Readiness}})
    async def ready(response: Response) -> Readiness:
        checks = await check_readiness(get_settings())
        ok = all(checks.values())
        response.status_code = 200 if ok else 503
        return Readiness(status="ready" if ok else "degraded", checks=checks)

    return app


app = create_app()
