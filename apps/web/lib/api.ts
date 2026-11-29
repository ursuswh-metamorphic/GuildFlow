import type { components } from "../../../packages/shared/api";
export type Schema<K extends keyof components["schemas"]> =
  components["schemas"][K];
let csrf = "";
export function setCSRF(value: string) {
  csrf = value;
}
export class APIError extends Error {
  constructor(
    public status: number,
    message: string,
    public requestId?: string,
  ) {
    super(message);
  }
}
export async function api<T>(
  path: string,
  method = "GET",
  body?: unknown,
  key?: string,
): Promise<T> {
  const headers: Record<string, string> = {};
  if (body !== undefined && !(body instanceof FormData))
    headers["Content-Type"] = "application/json";
  if (method !== "GET") headers["X-CSRF-Token"] = csrf;
  if (key) headers["Idempotency-Key"] = key;
  const response = await fetch("/api/v1" + path, {
    method,
    credentials: "same-origin",
    cache: "no-store",
    headers,
    body:
      body === undefined
        ? undefined
        : body instanceof FormData
          ? body
          : JSON.stringify(body),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    if (response.status === 401) {
      setCSRF("");
      window.dispatchEvent(new Event("session-expired"));
    }
    throw new APIError(
      response.status,
      data?.message || "The service could not complete this request.",
      data?.requestId,
    );
  }
  return data as T;
}
export function units(value: string) {
  const n = BigInt(value),
    whole = n / 1000000n,
    fraction = (n % 1000000n).toString().padStart(6, "0");
  return whole.toLocaleString("en-US") + "." + fraction;
}
