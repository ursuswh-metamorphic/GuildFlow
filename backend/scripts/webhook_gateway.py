"""Loopback-only tunnel origin: public webhook POST only; no app, DB, RPC or admin proxy."""

import httpx
from fastapi import FastAPI, Request, Response

app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)


@app.get("/")
def description():
    return Response(
        "GuildFlow synthetic GitHub evidence webhook receiver. No wallet or account login here.\n",
        media_type="text/plain",
        headers={"X-Content-Type-Options": "nosniff"},
    )


@app.post("/api/v1/webhooks/github")
async def webhook(request: Request):
    raw = bytearray()
    async for chunk in request.stream():
        raw.extend(chunk)
        if len(raw) > 262144:
            return Response(status_code=413)
    headers = {
        k: request.headers[k]
        for k in ["content-type", "x-hub-signature-256", "x-github-delivery", "x-github-event"]
        if k in request.headers
    }
    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=False) as client:
            result = await client.post(
                "http://127.0.0.1:8000/api/v1/webhooks/github", content=bytes(raw), headers=headers
            )
        return Response(
            result.content,
            status_code=result.status_code,
            media_type="application/json",
            headers={"Cache-Control": "no-store"},
        )
    except httpx.HTTPError:
        return Response(status_code=503)


if __name__ == "__main__":
    import argparse

    import uvicorn

    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=18080)
    options = parser.parse_args()
    if not 1024 <= options.port <= 65535:
        parser.error("Use a non-privileged loopback port")
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=options.port,
        access_log=False,
        log_level="warning",
        limit_concurrency=20,
        backlog=128,
    )
