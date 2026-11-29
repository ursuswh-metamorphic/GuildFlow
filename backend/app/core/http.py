import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError, OperationalError
from starlette.exceptions import HTTPException

from app.core.errors import APIError


class ValidationDetail(BaseModel):
    location: list[str | int]
    type: str


class ErrorResponse(BaseModel):
    code: str
    message: str
    requestId: str
    details: list[ValidationDetail] | None = None


class BodyLimitMiddleware:
    def __init__(self, app, maximum: int):
        self.app = app
        self.maximum = maximum

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        chunks = []
        total = 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            total += len(chunk)
            if total > self.maximum:
                response = JSONResponse(
                    {
                        "code": "PAYLOAD_TOO_LARGE",
                        "message": "The request exceeds the configured size limit.",
                        "requestId": str(uuid.uuid4()),
                    },
                    status_code=413,
                )
                return await response(scope, receive, send)
            chunks.append(chunk)
            if not message.get("more_body", False):
                break
        consumed = False

        async def replay():
            nonlocal consumed
            if not consumed:
                consumed = True
                return {"type": "http.request", "body": b"".join(chunks), "more_body": False}
            return await receive()

        return await self.app(scope, replay, send)


def install_errors(app: FastAPI) -> None:
    @app.middleware("http")
    async def request_metadata(request: Request, call_next):
        request.state.request_id = str(uuid.uuid4())
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    def response(request, status, code, message, details=None):
        body = {
            "code": code,
            "message": message,
            "requestId": getattr(request.state, "request_id", str(uuid.uuid4())),
        }
        if details is not None:
            body["details"] = details
        return JSONResponse(body, status_code=status, headers={"Cache-Control": "no-store"})

    @app.exception_handler(APIError)
    async def application_error(request, error):
        return response(request, error.status, error.code, error.message)

    @app.exception_handler(RequestValidationError)
    async def invalid_payload(request, error):
        # Do not echo supplied tokens, signatures, messages or request bodies in errors.
        details = [{"location": list(item["loc"]), "type": item["type"]} for item in error.errors()]
        return response(
            request, 422, "INVALID_REQUEST", "The request did not pass validation.", details
        )

    @app.exception_handler(IntegrityError)
    async def constraint_conflict(request, _):
        return response(
            request, 409, "CONFLICT", "The resource changed or violates a uniqueness constraint."
        )

    @app.exception_handler(OperationalError)
    async def database_unavailable(request, _):
        return response(
            request, 503, "DATABASE_UNAVAILABLE", "The database is temporarily unavailable."
        )

    @app.exception_handler(HTTPException)
    async def http_error(request, error):
        return response(
            request, error.status_code, "HTTP_ERROR", "The request could not be completed."
        )
