"""Actual GitHub attempt verification; never exports signatures, headers or payloads."""

import argparse
import json
import os
import re
import time
from datetime import UTC, datetime
from pathlib import Path

from dotenv import dotenv_values

from app.core.config import Settings
from app.integrations.github import GithubClient

ROOT = Path(__file__).resolve().parents[2]
GUID = "d812a8c4-ebeb-11f1-92da-7c1320f53577"
REPOSITORY = 1476520714


def verified_attempt(detail, receiver, guid=GUID):
    if (
        detail.get("guid") != guid
        or detail.get("event") != "pull_request"
        or detail.get("repository_id") != REPOSITORY
        or detail.get("redelivery") is not True
        or detail.get("url") != receiver
        or detail.get("status_code") != 202
    ):
        raise RuntimeError("REDELIVERY_SCOPE_OR_STATUS_MISMATCH")
    try:
        body = json.loads(detail["response"]["payload"])
    except (KeyError, TypeError, ValueError):
        raise RuntimeError("RECEIVER_RESPONSE_UNVERIFIED") from None
    if body != {"status": "Duplicate delivery already persisted."}:
        raise RuntimeError("RECEIVER_DID_NOT_CONFIRM_DEDUP")
    return {
        "attemptId": str(detail["id"]),
        "guid": guid,
        "deliveredAt": detail["delivered_at"],
        "receiverURL": receiver,
        "httpStatus": 202,
        "receiverConfirmedDuplicate": True,
    }


def choose_attempt(rows, excluded=()):
    eligible = [
        row
        for row in rows
        if row.get("guid") == GUID
        and row.get("event") == "pull_request"
        and row.get("repository_id") == REPOSITORY
        and row.get("redelivery") is True
        and str(row.get("id")) not in excluded
    ]
    return max(eligible, key=lambda row: row["delivered_at"], default=None)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--receiver", required=True)
    parser.add_argument("--redeliver", action="store_true")
    options = parser.parse_args()
    if not re.fullmatch(
        r"https://[a-z0-9-]+\.trycloudflare\.com/api/v1/webhooks/github", options.receiver
    ):
        raise RuntimeError("EXPECTED_VERIFIED_RECEIVER")
    values = dotenv_values(
        Path(os.environ["LOCALAPPDATA"]) / "GuildFlow/secrets/github.env", interpolate=False
    )
    github = GithubClient(
        Settings(**{key.removeprefix("GUILDFLOW_").lower(): value for key, value in values.items()})
    )
    try:
        token = github.app_token()
        config, _ = github.request("GET", "/app/hook/config", token)
        if config.get("url") != options.receiver:
            raise RuntimeError("APP_RECEIVER_CONFIGURATION_CHANGED")
        headers = {
            "Authorization": "Bearer " + token,
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2026-03-10",
            "Cache-Control": "no-cache",
        }

        def deliveries():
            response = github.client.get(
                "https://api.github.com/app/hook/deliveries?per_page=100", headers=headers
            )
            response.raise_for_status()
            return response.json()

        rows = deliveries()
        source = choose_attempt(rows)
        if source is None:
            raise RuntimeError("SYNTHETIC_DELIVERY_NOT_FOUND")
        before = {str(row["id"]) for row in rows}
        started = datetime.now(UTC)
        if options.redeliver:
            response = github.client.post(
                f"https://api.github.com/app/hook/deliveries/{source['id']}/attempts",
                headers=headers,
            )
            if response.status_code != 202:
                raise RuntimeError("REDELIVERY_REQUEST_NOT_ACCEPTED")
            source = None
            for _ in range(12):
                source = choose_attempt(deliveries(), before)
                if source is not None:
                    break
                time.sleep(3)
            if source is None:
                raise RuntimeError("NEW_ATTEMPT_PENDING_NOT_VERIFIED")
        detail, _ = github.request("GET", f"/app/hook/deliveries/{source['id']}", token)
        result = verified_attempt(detail, options.receiver)
        if options.redeliver:
            delivered = datetime.fromisoformat(result["deliveredAt"].replace("Z", "+00:00"))
            if delivered < started:
                raise RuntimeError("ATTEMPT_PREDATES_REQUEST")
        report = {
            "kind": "ACTUAL_GITHUB_REDELIVERY_AND_RECEIVER_DEDUP",
            "status": "PASS",
            "freshRetryRequested": options.redeliver,
            "checkedAt": datetime.now(UTC).isoformat(),
            **result,
            "claimLimit": (
                "Actual GitHub delivery/receiver dedup only; "
                "no new source record or work-quality acceptance."
            ),
        }
        (ROOT / "docs/testing/github-redelivery-verified.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        print(json.dumps(report))
    finally:
        github.close()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        message = str(error)
        code = message if re.fullmatch(r"[A-Z0-9_]{1,100}", message) else type(error).__name__
        print("STOPPED_SAFELY: " + code)
        raise SystemExit(1) from None
