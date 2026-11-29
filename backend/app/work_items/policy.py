from sqlalchemy import select

from app.core.errors import conflict, missing
from app.projects.models import ProjectParty
from app.work_items.models import Proposal
from app.work_items.router import active_manifest


def bind_proposal(db, project, payload):
    if payload.proposalId is None:
        return None
    proposal = db.get(Proposal, payload.proposalId)
    if proposal is None or proposal.project_id != project.id:
        raise missing()
    if proposal.status in {"STALE", "APPLIED"} or int(proposal.base_version) != int(
        payload.baseVersion
    ):
        raise conflict("The proposal base version is stale.")
    electorate = {
        str(user)
        for user in db.scalars(
            select(ProjectParty.user_id).where(
                ProjectParty.project_id == project.id, ProjectParty.role == "CONTRIBUTOR"
            )
        )
    }
    if electorate != set(proposal.electorate):
        raise conflict("Contributor changes made the reviewed proposal stale.")
    previous = active_manifest(db, project, int(payload.baseVersion)) or {}
    expected = {m["milestoneId"]: m for m in previous.get("milestones", [])}
    for mid in proposal.changes["removeMilestoneIds"]:
        expected.pop(mid, None)
    expected.update({m["milestoneId"]: m for m in proposal.changes["milestones"]})
    manifest = payload.manifest
    if expected != {m.milestoneId: m.model_dump() for m in manifest.milestones}:
        raise conflict("The frozen milestone changes must match the reviewed proposal.")
    for key in ["scope", "acceptanceCriteria"]:
        proposed = proposal.changes.get(key)
        expected_value = (
            proposed if proposed is not None else previous.get(key, getattr(manifest, key))
        )
        if getattr(manifest, key) != expected_value:
            raise conflict("The frozen scope must match the proposal.")
    return proposal.id


def activated_proposals(db, candidate, active_version):
    rows = db.scalars(select(Proposal).where(Proposal.project_id == candidate.project_id))
    for row in rows:
        if row.id == candidate.proposal_id:
            row.status = "APPLIED"
        elif row.status != "APPLIED" and int(row.base_version) < active_version:
            row.status = "STALE"
