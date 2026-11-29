import { NextRequest } from "next/server";
import { boundedBody, PayloadTooLarge } from "../../../../lib/http-body";
export const dynamic = "force-dynamic";
async function proxy(
  req: NextRequest,
  context: { params: Promise<{ path: string[] }> },
) {
  const { path } = await context.params;
  const origin = process.env.GUILDFLOW_API_ORIGIN || "http://127.0.0.1:8000";
  const target = new URL(
    "/api/v1/" + path.map(encodeURIComponent).join("/") + req.nextUrl.search,
    origin,
  );
  const headers = new Headers();
  for (const key of [
    "cookie",
    "origin",
    "content-type",
    "x-csrf-token",
    "idempotency-key",
  ]) {
    const value = req.headers.get(key);
    if (value) headers.set(key, value);
  }
  try {
    const response = await fetch(target, {
      method: req.method,
      headers,
      redirect: "manual",
      cache: "no-store",
      body: ["GET", "HEAD"].includes(req.method)
        ? undefined
        : await boundedBody(req),
      signal: AbortSignal.timeout(30000),
    });
    const outgoing = new Headers({ "Cache-Control": "no-store" });
    for (const key of ["content-type", "content-disposition", "location"]) {
      const v = response.headers.get(key);
      if (v) outgoing.set(key, v);
    }
    for (const cookie of response.headers.getSetCookie())
      outgoing.append("set-cookie", cookie);
    return new Response(response.body, {
      status: response.status,
      headers: outgoing,
    });
  } catch (error) {
    if (error instanceof PayloadTooLarge)
      return Response.json({ code: "PAYLOAD_TOO_LARGE", message: "The request exceeds the 256 KiB limit." },
        { status: 413, headers: { "Cache-Control": "no-store" } });
    return Response.json(
      {
        code: "API_UNAVAILABLE",
        message: "The API is unavailable. Retry after checking the connection.",
      },
      { status: 503 },
    );
  }
}
export {
  proxy as GET,
  proxy as POST,
  proxy as PUT,
  proxy as PATCH,
  proxy as DELETE,
};
