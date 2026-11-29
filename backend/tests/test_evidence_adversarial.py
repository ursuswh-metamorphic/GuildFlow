"""Malformed GitHub HTTP fixtures and isolated migration rollback; no live service claims."""

from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from app.core.config import Settings
from app.core.errors import APIError
from app.integrations.github import PERMISSIONS, GithubClient


@pytest.mark.parametrize(
    "attack",
    ["redirect", "write_token", "oversized", "wrong_repo", "bad_revision", "missing_actor"],
)
def test_invalid_github_resource_or_permissions_never_attests(attack):
    calls = []

    def respond(request):
        calls.append(str(request.url))
        assert request.url.host == "api.github.com"
        if attack == "redirect":
            return httpx.Response(302, headers={"location": "http://169.254.169.254/"})
        if request.method == "POST":
            permissions = dict(PERMISSIONS)
            if attack == "write_token":
                permissions["contents"] = "write"
            return httpx.Response(
                201, json={"token": "SYNTHETIC_TOKEN", "permissions": permissions}
            )
        if request.url.path == "/repositories/2":
            return httpx.Response(200, json={"id": 2, "full_name": "fixture/repo"})
        body = {
            "number": 7,
            "head": {"sha": "aa" * 20},
            "base": {"sha": "bb" * 20, "repo": {"id": 2}},
            "merge_commit_sha": None,
            "state": "open",
            "user": {"id": 100},
        }
        if attack == "oversized":
            body["body"] = "x" * 262145
        elif attack == "wrong_repo":
            body["base"]["repo"]["id"] = 3
        elif attack == "bad_revision":
            body["head"]["sha"] = "not-a-version"
        elif attack == "missing_actor":
            body["user"] = {}
        return httpx.Response(200, json=body)

    github = GithubClient(Settings(), httpx.MockTransport(respond))
    github.app_token = lambda: "SYNTHETIC_JWT"
    with pytest.raises(APIError):
        github.pull_request(SimpleNamespace(installation_id=1, repository_id=2), 7)
    assert all("169.254" not in url for url in calls)
    github.close()


def test_new_migrations_can_round_trip_in_owned_empty_schema(database_url):
    # database_url fixture guarantees a new guildflow_test_<uuid> schema, never public.
    assert "guildflow_test_" in database_url
    engine = create_engine(database_url)
    cfg = Config(str(Path(__file__).parents[1] / "alembic.ini"))
    cfg.set_main_option("script_location", str(Path(__file__).parents[1] / "migrations"))
    with engine.begin() as connection:
        cfg.attributes["connection"] = connection
        command.downgrade(cfg, "0003")
        assert "evidence_records" not in inspect(connection).get_table_names()
        command.upgrade(cfg, "head")
        assert {"evidence_records", "chain_events", "proposals", "tasks", "webhook_inbox"} <= set(
            inspect(connection).get_table_names()
        )
    engine.dispose()
