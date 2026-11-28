from fastapi import Request
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.config import Settings


def load_models() -> None:
    from app.agreements import models as agreements  # noqa: F401
    from app.auth import models as auth  # noqa: F401
    from app.projects import models as projects  # noqa: F401
    from app.workspace import models as workspace  # noqa: F401


def make_engine(settings: Settings):
    return create_engine(
        settings.database_url, pool_pre_ping=True, connect_args={"connect_timeout": 3}
    )


def database(request: Request):
    with Session(request.app.state.engine, expire_on_commit=False) as session:
        with session.begin():
            yield session
