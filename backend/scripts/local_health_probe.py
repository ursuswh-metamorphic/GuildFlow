"""Bounded local read-only monitoring/load probe; no auth, data reads or mutations."""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

import httpx


def probe(origin, requests=20, concurrency=2):
    parsed = urlsplit(origin)
    if (
        parsed.scheme != "http"
        or parsed.hostname not in {"localhost", "127.0.0.1"}
        or parsed.path
        or parsed.query
        or parsed.fragment
        or parsed.username
        or parsed.password
        or not 1 <= requests <= 100
        or not 1 <= concurrency <= 4
    ):
        raise ValueError("BOUNDED_LOOPBACK_PROBE_REQUIRED")

    def one(number):
        started = time.monotonic()
        with httpx.Client(timeout=10, trust_env=False, follow_redirects=False) as client:
            response = client.get(origin + ("/health/ready" if number % 2 else "/health/live"))
            return {
                "status": response.status_code,
                "latencyMs": round((time.monotonic() - started) * 1000),
                "ready": response.json().get("status") in {"ready", "live"},
            }

    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        rows = list(pool.map(one, range(requests)))
    latencies = sorted(row["latencyMs"] for row in rows)
    return {
        "kind": "ACTUAL_BOUNDED_LOCAL_READ_ONLY_PROBE",
        "origin": origin,
        "requests": requests,
        "concurrency": concurrency,
        "successful": sum(r["status"] == 200 and r["ready"] for r in rows),
        "p50Ms": latencies[len(rows) // 2],
        "p95Ms": latencies[min(len(rows) - 1, int(len(rows) * 0.95))],
        "maxMs": max(latencies),
        "rows": rows,
        "mutations": 0,
        "limitation": "Health endpoints only; not throughput or authenticated workflow capacity",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origin", required=True)
    parser.add_argument("--requests", type=int, default=20)
    parser.add_argument("--concurrency", type=int, default=2)
    args = parser.parse_args()
    print(json.dumps(probe(args.origin, args.requests, args.concurrency), indent=2))


if __name__ == "__main__":
    main()
