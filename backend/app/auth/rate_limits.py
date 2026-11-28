from datetime import UTC, datetime

from fastapi import Request
from sqlalchemy.dialects.postgresql import insert

from app.auth.crypto import sha256
from app.auth.models import RateLimit
from app.core.errors import APIError


def consume(request: Request, scope: str, subject: str, maximum: int, seconds: int = 900) -> None:
    now = datetime.now(UTC).timestamp()
    start = int(now) // seconds * seconds
    key = sha256(f"{scope}\0{subject}\0{start}")
    # Separate committed transaction: failed authentication must still consume its attempt quota.
    with request.app.state.engine.begin() as connection:
        row = connection.execute(
            insert(RateLimit)
            .values(
                key=key,
                count=1,
                expires_at=datetime.fromtimestamp(start + seconds, UTC),
            )
            .on_conflict_do_update(
                index_elements=["key"],
                set_={"count": RateLimit.count + 1},
                where=RateLimit.count < maximum,
            )
            .returning(RateLimit.count)
        ).scalar_one_or_none()
    if row is None:
        raise APIError(429, "RATE_LIMITED", "Too many attempts; retry after the rate-limit window.")


def client_ip(request: Request) -> str:
    # Untrusted forwarding headers never select an authentication rate-limit identity.
    return request.client.host if request.client else "unknown"
