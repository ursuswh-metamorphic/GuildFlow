"""Actual App verification. Operator credentials remain in private local configuration."""

import json
import os
import re
import sys
from pathlib import Path
from types import SimpleNamespace

from dotenv import dotenv_values

from app.core.config import Settings
from app.core.errors import APIError
from app.integrations.github import PERMISSIONS, GithubClient


def main():
    source = Path(os.environ["LOCALAPPDATA"]) / "GuildFlow/secrets/github.env"
    values = dotenv_values(source, interpolate=False)
    settings = Settings(**{k.removeprefix("GUILDFLOW_").lower(): v for k, v in values.items()})
    target = Path(__file__).parents[2] / "docs/testing"
    repository = json.loads((target / "github-demo-repository.json").read_text(encoding="utf-8"))
    github = GithubClient(settings)
    try:
        app, _ = github.request("GET", "/app", github.app_token())
        if (
            app["owner"]["login"].lower() != "ursuswh-metamorphic"
            or app["permissions"] != PERMISSIONS
        ):
            raise APIError(
                503, "APP_SCOPE_MISMATCH", "Verify owner and minimal read-only permissions."
            )
        installed, _ = github.request(
            "GET",
            "/repos/ursuswh-metamorphic/GuildFlow-Evidence-Demo/installation",
            github.app_token(),
        )
        if installed.get("repository_selection") != "selected":
            raise APIError(
                503, "SELECTED_REPOSITORY_REQUIRED", "Select only the authorized demo repository."
            )
        token = github.installation_token(
            SimpleNamespace(
                installation_id=installed["id"], repository_id=repository["repositoryId"]
            )
        )
        scoped, _ = github.request("GET", "/installation/repositories", token)
        if (
            scoped["total_count"] != 1
            or scoped["repositories"][0]["id"] != repository["repositoryId"]
        ):
            raise APIError(
                503, "REPOSITORY_SCOPE_MISMATCH", "Expected exactly the demo repository."
            )
        report = {
            "kind": "LIVE_GITHUB_APP_INSTALLATION_VERIFICATION",
            "status": "PASS",
            "appId": app["id"],
            "slug": app["slug"],
            "installationId": installed["id"],
            "repositoryId": repository["repositoryId"],
            "permissions": PERMISSIONS,
            "repositorySelection": "selected",
            "runtimeTokenRepositoryCount": 1,
            "note": "Actual App authentication and repository readback. "
            "User OAuth/PR collection remain separate.",
        }
        if "--webhook-url" in sys.argv:
            url = sys.argv[sys.argv.index("--webhook-url") + 1]
            if not re.fullmatch(
                r"https://[a-z0-9-]+\.trycloudflare\.com/api/v1/webhooks/github", url
            ):
                raise ValueError("Expected the verified webhook-only HTTPS tunnel endpoint")
            configured, _ = github.request(
                "PATCH", "/app/hook/config", github.app_token(), {"url": url}
            )
            if configured.get("url") != url:
                raise ValueError("Webhook configuration was not verified")
            report["activeWebhookURL"] = url
        pr_path = target / "github-demo-pr.json"
        if pr_path.exists():
            number = json.loads(pr_path.read_text(encoding="utf-8"))["number"]
            pull, raw, url = github.pull_request(
                SimpleNamespace(
                    installation_id=installed["id"], repository_id=repository["repositoryId"]
                ),
                number,
            )
            report["actualPullReadback"] = {
                "number": pull["number"],
                "url": url,
                "authorId": pull["user"]["id"],
                "headSha": pull["head"]["sha"],
                "snapshotBytes": len(raw),
                "contributorOAuthMappingVerified": False,
            }
        if "--redeliver" in sys.argv or "--check-deliveries" in sys.argv:
            headers = {
                "Authorization": "Bearer " + github.app_token(),
                "Accept": "application/vnd.github+json",
            }
            deliveries = github.client.get(
                "https://api.github.com/app/hook/deliveries", headers=headers
            )
            deliveries.raise_for_status()
            report["recentDeliveryStatus"] = [
                {"id": d["id"], "event": d["event"], "statusCode": d["status_code"]}
                for d in deliveries.json()[:5]
            ]
            delivery = next((d for d in deliveries.json() if d["event"] == "pull_request"), None)
            if delivery and "--redeliver" in sys.argv:
                retried = github.client.post(
                    "https://api.github.com/app/hook/deliveries/"
                    + str(delivery["id"])
                    + "/attempts",
                    headers=headers,
                )
                report["webhookRedelivery"] = {
                    "deliveryId": delivery["id"],
                    "httpStatus": retried.status_code,
                }
        (target / "github-app-verification.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        print(json.dumps(report))
    except APIError as error:
        print(json.dumps({"status": "BLOCKED", "code": error.code, "message": error.message}))
        raise SystemExit(1) from None
    finally:
        github.close()


if __name__ == "__main__":
    main()
