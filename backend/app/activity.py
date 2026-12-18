"""Read authoritative project facts. Only the recipient's read receipts are writable."""

from datetime import date, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.schemas import Input
from app.auth.dependencies import Actor, actor, mutation
from app.core.db import database
from app.core.errors import missing
from app.intelligence.models import AnalysisJob
from app.projects.access import project_access

router = APIRouter(prefix="/api/v1", tags=["activity"])
Key = Annotated[str, Field(pattern=r"^[a-z]+/[a-z0-9/-]{1,110}$")]
Search = Annotated[str, Query(max_length=160, pattern=r"^[^\x00]*$")]


class ActivityItem(BaseModel):
    event_key: str
    project_id: UUID | None
    actor_id: UUID | None
    entity: str
    kind: str
    headline: str
    detail: str | None
    related: str | None
    at_time: datetime | None
    seen: bool


class ActivityPage(BaseModel):
    items: list[ActivityItem]
    nextCursor: str | None


class MarkRead(Input):
    keys: list[Key] = Field(min_length=1, max_length=100)


class Revision(BaseModel):
    revision: int
    actor_id: UUID | None
    observed_at: datetime | None
    snapshot: dict


FEED = "SELECT * FROM project_activity WHERE project_id=:project"
INBOX = """
SELECT a.* FROM project_activity a JOIN project_parties p
 ON p.project_id=a.project_id AND p.user_id=:uid
WHERE (a.kind='TASK' AND a.recipient=:uid AND a.at_time IS NOT NULL)
 OR (a.kind='AGREEMENT' AND EXISTS (
    SELECT 1 FROM agreements x WHERE x.id::text=a.entity AND x.status='SIGNING'
    AND NOT EXISTS(SELECT 1 FROM signatures s WHERE s.agreement_id=x.id AND s.user_id=:uid)))
 OR (a.kind='PROPOSAL' AND p.role='CONTRIBUTOR' AND EXISTS(
    SELECT 1 FROM proposals x WHERE x.id::text=a.entity AND x.status='OPEN'
    AND x.electorate ? CAST(:uid AS text)
    AND NOT EXISTS(SELECT 1 FROM votes v WHERE v.proposal_id=x.id AND v.voter_id=:uid)))
 OR (a.kind IN ('DISCUSSION','REVIEW','EVIDENCE','ISSUE','VOTE') AND a.actor_id<>:uid)
 OR (a.kind='CHAIN' AND a.headline IN ('DisputeOpened','DisputeResolved',
    'TrancheSettled','TrancheRefunded','MilestoneFunded','EvidenceSubmitted','TrancheAccepted'))
UNION ALL
SELECT NULL,'invite/'||id,'INVITE',NULL,id::text,created_at,'Invitation · '||role,
 'Use your private invitation link to accept.',NULL,NULL FROM invites
 WHERE email=:email AND accepted_at IS NULL AND expires_at>now()
"""


def params(identity):
    return {"uid": identity.user.id, "email": identity.user.email}


def page(db, source, values, limit, cursor):
    # The cursor must itself be visible under this exact scope. Unknown dates sort last.
    prefix = (
        "WITH scoped AS ("
        + source
        + """), visible AS (
      SELECT scoped.*,coalesce(at_time,'-infinity'::timestamptz) AS sort_time,
       (r.event_key IS NOT NULL) AS seen
      FROM scoped LEFT JOIN inbox_reads r ON scoped.event_key=r.event_key AND r.recipient=:uid
    ) """
    )
    where = ""
    if cursor:
        where = """WHERE (sort_time,event_key) < (
          SELECT sort_time,event_key FROM visible WHERE event_key=:cursor)"""
    rows = (
        db.execute(
            text(
                prefix
                + "SELECT * FROM visible "
                + where
                + " ORDER BY sort_time DESC,event_key DESC LIMIT :n"
            ),
            {**values, "cursor": cursor, "n": limit + 1},
        )
        .mappings()
        .all()
    )
    return ActivityPage(
        items=[ActivityItem(**r) for r in rows[:limit]],
        nextCursor=rows[limit - 1]["event_key"] if len(rows) > limit else None,
    )


@router.get("/projects/{project_id}/activity", response_model=ActivityPage)
def activity(
    project_id: UUID,
    kind: Search = "",
    q: Search = "",
    entity: Search = "",
    by: UUID | None = None,
    start: date | None = None,
    end: date | None = None,
    event: Key | None = None,
    cursor: Key | None = None,
    limit: int = Query(25, ge=1, le=100),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project_access(db, project_id, identity)
    values = {**params(identity), "project": project_id}
    source = FEED
    for key, value, predicate in [
        ("kind", kind, "kind=:kind"),
        ("by", by, "actor_id=:by"),
        (
            "entity",
            entity,
            "(entity=:entity OR related=:entity OR EXISTS (SELECT 1 FROM "
            "ai_discussion_events d WHERE d.project_id=:project AND d.id::text=entity "
            "AND d.source_link->>'targetId'=:entity))",
        ),
        ("event", event, "event_key=:event"),
        ("start", start, "(at_time AT TIME ZONE 'UTC')::date>=:start"),
        ("end", end, "(at_time AT TIME ZONE 'UTC')::date<=:end"),
        ("q", q, "strpos(lower(concat_ws(' ',headline,detail,entity,related)),lower(:q))>0"),
    ]:
        if value:
            source += " AND " + predicate
            values[key] = value
    result = page(db, source, values, limit, cursor)
    if event and not result.items:
        raise missing()
    return result


@router.get("/inbox", response_model=ActivityPage)
def inbox(
    cursor: Key | None = None,
    limit: int = Query(25, ge=1, le=100),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    return page(db, INBOX, params(identity), limit, cursor)


@router.post("/inbox/read", response_model=list[str])
def mark_read(
    payload: MarkRead, identity: Actor = Depends(mutation), db: Session = Depends(database)
):
    keys = sorted(set(payload.keys))
    visible = db.scalars(
        text("SELECT event_key FROM (" + INBOX + ") i WHERE event_key=ANY(:keys)"),
        {**params(identity), "keys": keys},
    ).all()
    if sorted(visible) != keys:
        raise missing()
    db.execute(
        text(
            "INSERT INTO inbox_reads(recipient,event_key) VALUES (:uid,:key) ON CONFLICT DO NOTHING"
        ),
        [{"uid": identity.user.id, "key": k} for k in keys],
    )
    return keys


@router.get("/projects/{project_id}/tasks/{task_id}/revisions", response_model=list[Revision])
def revisions(
    project_id: UUID,
    task_id: UUID,
    before: int = Query(2147483647, gt=0, le=2147483647),
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    project_access(db, project_id, identity)
    rows = (
        db.execute(
            text("""
      SELECT r.* FROM task_revisions r JOIN tasks t ON t.id=r.task_id
      WHERE t.project_id=:project AND r.task_id=:task AND r.revision<:before
      ORDER BY r.revision DESC LIMIT 25
    """),
            {"project": project_id, "task": task_id, "before": before},
        )
        .mappings()
        .all()
    )
    if not rows and before == 2147483647:
        raise missing()
    return [Revision(**r) for r in rows]


class Source(BaseModel):
    title: str
    body: str
    taskKey: str | None = None
    supersededBy: str | None = None


@router.get("/projects/{project_id}/source", response_model=Source)
def source_record(
    project_id: UUID, event: Key, identity: Actor = Depends(actor), db: Session = Depends(database)
):
    project_access(db, project_id, identity)
    row = (
        db.execute(text(FEED + " AND event_key=:key"), {"project": project_id, "key": event})
        .mappings()
        .first()
    )
    if not row:
        raise missing()
    kind = row["kind"]
    title = row["headline"]
    body = row["detail"] or ""
    task_key = None
    successor = None
    values = {"p": project_id, "id": row["entity"]}

    def read(sql):
        return db.execute(text(sql), values).mappings().one()

    if kind == "TASK":
        values["revision"] = int(event.split("/")[-1])
        item = read("""SELECT snapshot FROM task_revisions r JOIN tasks t ON t.id=r.task_id
                     WHERE t.project_id=:p AND t.id::text=:id AND r.revision=:revision""")[
            "snapshot"
        ]
        body = "\n".join(
            x.replace("_", " ").capitalize() + " - " + str(item.get(x) or "—")
            for x in (
                "title",
                "description",
                "acceptance_criteria",
                "assignee_id",
                "status",
                "due_date",
            )
        )
    elif kind == "MILESTONE":
        m = read("SELECT payload FROM milestone_drafts WHERE project_id=:p AND id::text=:id")[
            "payload"
        ]
        body = m["title"] + "\n" + m["scope"] + "\n" + m["acceptanceCriteria"]
    elif kind in {"AGREEMENT", "SIGNATURE"}:
        a = read("""SELECT manifest_jcs::jsonb AS m FROM agreements
                  WHERE project_id=:p AND id::text=:id""")["m"]
        body = a["title"] + "\n" + a["scope"] + "\n" + a["acceptanceCriteria"] + "\n" + body
    elif kind in {"DISCUSSION", "REVIEW", "EVIDENCE"}:
        if kind == "EVIDENCE":
            record = read("""SELECT task_id,task_revision,record_hash FROM evidence_records
                WHERE project_id=:p AND id=:id""")
            successor = db.scalar(
                text("""SELECT id FROM evidence_records WHERE project_id=:p
                AND supersedes_id=:id ORDER BY id LIMIT 1"""),
                values,
            )
            body += "\nRecord hash " + record["record_hash"]
        else:
            record = read("""SELECT source_link->>'targetId' AS task_id,task_revision
                FROM ai_discussion_events WHERE project_id=:p AND id::text=:id""")
        if record["task_revision"]:
            task_key = f"task/{record['task_id']}/{record['task_revision']}"
        elif kind == "EVIDENCE":
            body += "\nTask revision unavailable for legacy evidence."
    return Source(title=title, body=body, taskKey=task_key, supersededBy=successor)


@router.get("/projects/{project_id}/citation", response_model=Source)
def citation(
    project_id: UUID,
    analysis: UUID,
    sourceId: Search,
    identity: Actor = Depends(actor),
    db: Session = Depends(database),
):
    """Expose only a cited, originally authorized text from a completed job."""
    project_access(db, project_id, identity)
    job = db.get(AnalysisJob, analysis)
    if not job or job.project_id != project_id or job.status != "SUCCEEDED" or not job.result:
        raise missing()
    result = job.result["analysis"]
    references = [*result["scope"]["agreementCitations"]]
    for requirement in result["requirements"]:
        references.extend(requirement["citations"])
    if not any(c["sourceId"] == sourceId for c in references):
        raise missing()
    for source in job.context["sources"]:
        if source["id"] == sourceId:
            return Source(title="Captured source · v" + job.base_version, body=source["text"])
    raise missing()
