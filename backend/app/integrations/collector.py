"""Durable bounded webhook readback; raw webhook identity is never accepted as provenance."""

import json
from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.evidence.service import collect_pull
from app.evidence.storage import decrypt
from app.integrations.models import GithubBinding, GithubIntegration, WebhookInbox
from app.projects.models import Project


def process_one(engine, settings, github, heartbeat=None):
    with Session(engine) as db, db.begin():
        row = db.scalar(
            select(WebhookInbox)
            .where(
                WebhookInbox.status.in_(["QUEUED", "RETRY"]),
                WebhookInbox.next_attempt_at <= func.now(),
            )
            .order_by(WebhookInbox.received_at)
            .with_for_update(skip_locked=True)
            .limit(1)
        )
        if row is None:
            return False
        row.attempts += 1
        try:
            # A nested transaction preserves the durable retry counter on collection failure.
            with db.begin_nested():
                payload = json.loads(
                    decrypt(settings, row.ciphertext, "webhook:" + row.delivery_id)
                )
                installation = payload.get("installation", {}).get("id")
                if row.event in {"installation", "installation_repositories"}:
                    if payload.get("installation", {}).get("app_id") != settings.github_app_id:
                        row.status = "IGNORED"
                        return True
                    ids = {r.get("id") for r in payload.get("repositories_removed", [])}
                    if payload.get("action") in {"deleted", "suspend"} or ids:
                        query = select(GithubIntegration).where(
                            GithubIntegration.installation_id == installation
                        )
                        if ids:
                            query = query.where(GithubIntegration.repository_id.in_(ids))
                        for integration in db.scalars(query):
                            integration.active = False
                    row.status = "PROCESSED"
                    return True
                if row.event != "pull_request":
                    row.status = "IGNORED"
                    return True
                repository = payload.get("repository", {}).get("id")
                number = payload.get("number")
                if (
                    type(installation) is not int
                    or type(repository) is not int
                    or type(number) is not int
                    or number <= 0
                ):
                    row.status = "UNMATCHED"
                    return True
                bindings = list(
                    db.scalars(
                        select(GithubBinding)
                        .join(GithubIntegration)
                        .where(
                            GithubIntegration.active.is_(True),
                            GithubIntegration.installation_id == installation,
                            GithubIntegration.repository_id == repository,
                            GithubBinding.pull_number == number,
                        )
                        .order_by(GithubIntegration.project_id, GithubBinding.id)
                        .limit(101)
                    )
                )
                if len(bindings) > 100:
                    row.status = "FAILED"
                    return True
                for binding in bindings:
                    if heartbeat:
                        heartbeat()
                    integration = db.get(GithubIntegration, binding.integration_id)
                    project = db.scalar(
                        select(Project)
                        .where(Project.id == integration.project_id)
                        .with_for_update(skip_locked=True)
                    )
                    if project is None:
                        raise RuntimeError("Project is busy; retry durably")
                    collect_pull(db, project, binding, github, settings)
                row.status = "PROCESSED" if bindings else "UNMATCHED"
        except Exception:
            # Never log exception bodies: they can carry source text or token-bearing headers.
            row.status = "FAILED" if row.attempts >= 3 else "RETRY"
            row.next_attempt_at = func.now() + timedelta(seconds=15 * 2 ** (row.attempts - 1))
        return True
