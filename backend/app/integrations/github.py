"""GitHub App read-only collection. No user-supplied URL, redirects, PAT or git-email identity."""

import json
import re
import time

import httpx
import jwt

from app.core.errors import APIError

API = "https://api.github.com"
VERSION = "2026-03-10"
PERMISSIONS = {"metadata": "read", "contents": "read", "pull_requests": "read"}


def number(value):
    if type(value) is not int or not 0 < value < 2**63:
        raise APIError(
            503, "INVALID_GITHUB_RESPONSE", "GitHub returned an invalid numeric identifier."
        )
    return value


def repo_name(value):
    if (
        not isinstance(value, str)
        or not re.fullmatch(r"[A-Za-z0-9-]{1,39}/[A-Za-z0-9._-]{1,100}", value)
        or value.split("/")[1] in {".", ".."}
    ):
        raise APIError(
            503, "INVALID_GITHUB_RESPONSE", "GitHub returned an invalid repository name."
        )
    return value


class GithubClient:
    def __init__(self, settings, transport=None):
        self.settings = settings
        # Explicit transport injection is for tests, never a runtime alternate-host setting.
        self.client = httpx.Client(timeout=10, follow_redirects=False, transport=transport)

    def close(self):
        self.client.close()

    def request(self, method, path, token=None, payload=None, oauth=False):
        if not path.startswith("/") or path.startswith("//") or ".." in path.split("/"):
            raise APIError(
                500, "GITHUB_PATH_FORBIDDEN", "Only constructed GitHub API paths are permitted."
            )
        url = "https://github.com/login/oauth/access_token" if oauth else API + path
        headers = {
            "Accept": "application/json" if oauth else "application/vnd.github+json",
            "X-GitHub-Api-Version": VERSION,
        }
        if token:
            headers["Authorization"] = "Bearer " + token
        try:
            with self.client.stream(method, url, headers=headers, json=payload) as response:
                if response.status_code not in {200, 201}:
                    raise APIError(
                        503,
                        "GITHUB_ACCESS_UNAVAILABLE",
                        "GitHub access is unavailable; no source verification was recorded.",
                    )
                data = bytearray()
                for chunk in response.iter_bytes(chunk_size=65536):
                    data.extend(chunk)
                    if len(data) > 262144:
                        raise APIError(
                            422,
                            "GITHUB_SNAPSHOT_TOO_LARGE",
                            "The source snapshot exceeds the private collection quota.",
                        )
            raw = bytes(data)
            body = json.loads(raw)
            if not isinstance(body, dict):
                raise ValueError("Expected object")
            return body, raw
        except APIError:
            raise
        except (httpx.HTTPError, ValueError, TypeError):
            raise APIError(
                503, "GITHUB_UNAVAILABLE", "The GitHub response could not be verified."
            ) from None

    def app_token(self):
        s = self.settings
        if not s.github_app_id or not s.github_app_private_key:
            raise APIError(
                503, "GITHUB_NOT_CONFIGURED", "A read-only GitHub App must be configured."
            )
        try:
            now = int(time.time())
            return jwt.encode(
                {"iat": now - 60, "exp": now + 540, "iss": str(s.github_app_id)},
                s.github_app_private_key.get_secret_value(),
                algorithm="RS256",
            )
        except (ValueError, TypeError, jwt.PyJWTError):
            raise APIError(
                503, "GITHUB_NOT_CONFIGURED", "GitHub App authentication is unavailable."
            ) from None

    def exchange(self, code, verifier):
        s = self.settings
        if not s.github_client_id or not s.github_client_secret:
            raise APIError(
                503, "GITHUB_NOT_CONFIGURED", "GitHub OAuth credentials must be configured."
            )
        body, _ = self.request(
            "POST",
            "/login/oauth/access_token",
            payload={
                "client_id": s.github_client_id,
                "client_secret": s.github_client_secret.get_secret_value(),
                "code": code,
                "redirect_uri": s.github_callback_url,
                "code_verifier": verifier,
            },
            oauth=True,
        )
        if (
            not isinstance(body.get("access_token"), str)
            or body.get("token_type", "").lower() != "bearer"
        ):
            raise APIError(401, "GITHUB_AUTHORIZATION_FAILED", "GitHub authorization failed.")
        return body["access_token"]

    def user(self, token):
        user, _ = self.request("GET", "/user", token)
        number(user.get("id"))
        if not isinstance(user.get("login"), str) or len(user["login"]) > 100:
            raise APIError(503, "INVALID_GITHUB_RESPONSE", "GitHub identity is incomplete.")
        return user

    def authorized_repository(self, token, installation_id, repository_id):
        installation, _ = self.request(
            "GET", f"/app/installations/{installation_id}", self.app_token()
        )
        if (
            number(installation.get("id")) != installation_id
            or number(installation.get("app_id")) != self.settings.github_app_id
            or installation.get("suspended_at")
        ):
            raise APIError(
                403,
                "GITHUB_INSTALLATION_FORBIDDEN",
                "This installation is not available to the configured App.",
            )
        for page in range(1, 6):
            response, _ = self.request(
                "GET",
                f"/user/installations/{installation_id}/repositories?per_page=100&page={page}",
                token,
            )
            repos = response.get("repositories")
            if not isinstance(repos, list):
                break
            for repo in repos:
                if repo.get("id") == repository_id:
                    repo_name(repo.get("full_name"))
                    return repo
            if len(repos) < 100:
                break
        raise APIError(
            403, "GITHUB_REPOSITORY_FORBIDDEN", "Authorize this exact installed repository first."
        )

    def installation_token(self, integration):
        body, _ = self.request(
            "POST",
            f"/app/installations/{integration.installation_id}/access_tokens",
            self.app_token(),
            {"repository_ids": [integration.repository_id], "permissions": PERMISSIONS},
        )
        if (
            not isinstance(body.get("token"), str)
            or any(body.get("permissions", {}).get(p) != "read" for p in PERMISSIONS)
            or any(value != "read" for value in body.get("permissions", {}).values())
        ):
            raise APIError(
                503,
                "GITHUB_PERMISSION_MISMATCH",
                "A scoped read-only installation token is required.",
            )
        return body["token"]

    def pull_request(self, integration, pull_number):
        token = self.installation_token(integration)
        repo, _ = self.request("GET", f"/repositories/{integration.repository_id}", token)
        if number(repo.get("id")) != integration.repository_id:
            raise APIError(503, "GITHUB_REPOSITORY_MISMATCH", "Repository identity changed.")
        full_name = repo_name(repo.get("full_name"))
        pull, raw = self.request("GET", f"/repos/{full_name}/pulls/{pull_number}", token)
        try:
            if (
                number(pull["number"]) != pull_number
                or number(pull["base"]["repo"]["id"]) != integration.repository_id
            ):
                raise ValueError("PR scope mismatch")
            for sha in [pull["head"]["sha"], pull["base"]["sha"]]:
                if not re.fullmatch(r"[0-9a-f]{40}", sha):
                    raise ValueError("Invalid revision")
            if pull.get("merge_commit_sha") is not None and not re.fullmatch(
                r"[0-9a-f]{40}", pull["merge_commit_sha"]
            ):
                raise ValueError("Invalid merge revision")
            number(pull["user"]["id"])
            if pull["state"] not in {"open", "closed"}:
                raise ValueError("Invalid PR state")
        except (KeyError, TypeError, ValueError):
            raise APIError(
                503, "INVALID_GITHUB_RESPONSE", "The PR resource/version could not be verified."
            ) from None
        return pull, raw, "https://github.com/" + full_name + "/pull/" + str(pull_number)
