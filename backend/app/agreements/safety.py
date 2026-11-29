import json

from sqlalchemy import select

from app.agreements.models import AgreementCandidate, AgreementTerm
from app.core.errors import conflict


def check_amendment(db, project, manifest, registry):
    """Pin every funded obligation forever, including settled/refunded milestones."""
    funded = registry.funded_snapshot(project)["milestones"]
    proposed = {m.milestoneId: m.model_dump() for m in manifest.milestones}
    for milestone_id, snapshot in funded.items():
        original = db.scalar(
            select(AgreementCandidate).where(
                AgreementCandidate.project_id == project.id,
                AgreementCandidate.version == int(snapshot["version"]),
                AgreementCandidate.status.in_(["ACTIVE", "SUPERSEDED"]),
            )
        )
        if original is None:
            raise conflict("Import the original funded manifest before amending this project.")
        term = db.get(AgreementTerm, (original.id, milestone_id))
        if term is None or term.leaf_hash != snapshot["termsHash"]:
            raise conflict("The funded terms do not match the immutable local commitment.")
        old = json.loads(original.manifest_jcs)
        pinned = next((m for m in old["milestones"] if m["milestoneId"] == milestone_id), None)
        if proposed.get(milestone_id) != pinned or any(
            getattr(manifest, key) != old[key] for key in ["scope", "acceptanceCriteria", "title"]
        ):
            raise conflict("Funded milestone terms and project scope are immutable.")
    return funded
