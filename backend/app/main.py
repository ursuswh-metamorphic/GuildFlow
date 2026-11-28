from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.agreements.chain import RegistryRPC
from app.agreements.router import router as agreements_router
from app.auth.mail import SMTPMailer
from app.auth.router import router as auth_router
from app.core.config import Settings, get_settings
from app.core.db import load_models, make_engine
from app.core.http import BodyLimitMiddleware, install_errors
from app.core.readiness import check_readiness
from app.projects.router import router as projects_router
from app.workspace.router import router as workspace_router


class Liveness(BaseModel):
    status: Literal["live"] = "live"


class Readiness(BaseModel):
    status: Literal["ready", "degraded"]
    checks: dict[str, bool]


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    load_models()
    engine = make_engine(settings)

    @asynccontextmanager
    async def lifespan(_):
        yield
        engine.dispose()

    app = FastAPI(title="GuildFlow API", version="0.1.0", lifespan=lifespan)
    app.state.settings = settings
    app.state.engine = engine
    app.state.registry = RegistryRPC(settings)
    app.state.mailer = SMTPMailer(settings)
    install_errors(app)
    app.add_middleware(BodyLimitMiddleware, maximum=settings.body_limit_bytes)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.allowed_origin],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "X-CSRF-Token", "Idempotency-Key"],
    )

    @app.get("/health/live", response_model=Liveness)
    async def live() -> Liveness:
        return Liveness()

    @app.get("/health/ready", response_model=Readiness, responses={503: {"model": Readiness}})
    async def ready(response: Response) -> Readiness:
        checks = await check_readiness(settings)
        ok = all(checks.values())
        response.status_code = 200 if ok else 503
        return Readiness(status="ready" if ok else "degraded", checks=checks)

    app.include_router(auth_router)
    app.include_router(workspace_router)
    app.include_router(projects_router)
    app.include_router(agreements_router)
    return app


app = create_app()
