"""Project ACL first; allowlisted text only, never decrypt evidence or read credentials."""

import json

from sqlalchemy import select

from app.agreements.models import AgreementCandidate
from app.core.errors import APIError, conflict
from app.evidence.models import Evidence, EvidenceBatch, EvidenceProof
from app.evidence.service import verify_record
from app.intelligence.graph import Edge, Source, digest, source_dict
from app.intelligence.models import AnalysisJob, DiscussionEvent, ParticipantPreference
from app.projects.access import project_access
from app.projects.models import ProjectParty
from app.work_items.models import Proposal, Task, Vote


class ProjectContextAssembler:
    def assemble(self, db, project_id, identity, registry, issue_id=None, exclude_analysis_id=None):
        project = project_access(db, project_id, identity)
        chain = registry.snapshot(project, confirmed=True)
        version = str(int(project.active_version))
        if chain["version"] != int(version):
            raise conflict("Reconcile the active agreement before analysis.")
        signed = db.scalar(
            select(AgreementCandidate).where(
                AgreementCandidate.project_id == project.id,
                AgreementCandidate.version == int(version),
                AgreementCandidate.status == "ACTIVE",
            )
        )
        if int(version) and (not signed or signed.manifest_hash != chain["manifestHash"]):
            raise conflict("Import the current confirmed agreement before analysis.")
        sources, edges = [], []

        def add(id, kind, text, trust, row, effective=None):
            observed = row.created_at.isoformat() if hasattr(row, "created_at") else ""
            sources.append(source_dict(Source(id, kind, text, trust, version, effective, observed)))
            return id

        def edge(a, b, kind):
            edges.append(vars(Edge(a, b, kind, "STORED_PROJECT_LINK")))

        manifest = json.loads(signed.manifest_jcs) if signed else None
        milestones = {}
        if signed:
            effective = f"chain:{project.chain_id}:block:{signed.confirmed_block}"
            root = add(
                f"agreement:{signed.id}:scope",
                "AGREEMENT",
                manifest["scope"],
                "SIGNED",
                signed,
                effective,
            )
            criteria = add(
                f"agreement:{signed.id}:criteria",
                "ACCEPTANCE_CRITERIA",
                manifest["acceptanceCriteria"],
                "SIGNED",
                signed,
                effective,
            )
            edge(root, criteria, "HAS_CRITERIA")
            for milestone in manifest["milestones"]:
                mid = add(
                    f"milestone:{milestone['milestoneId']}",
                    "MILESTONE",
                    milestone["title"]
                    + "\n"
                    + milestone["scope"]
                    + "\n"
                    + milestone["acceptanceCriteria"],
                    "SIGNED",
                    signed,
                    effective,
                )
                milestones[milestone["milestoneId"]] = mid
                edge(root, mid, "CONTAINS")
        parties = list(
            db.scalars(
                select(ProjectParty)
                .where(ProjectParty.project_id == project.id)
                .order_by(ProjectParty.user_id)
            )
        )
        wallet_parties = {}
        for party in parties:
            pid = add(f"party:{party.user_id}", "PARTY", party.role, "PROJECT_RECORD", project)
            wallet_parties[party.wallet_address] = pid
        if manifest:
            for milestone in manifest["milestones"]:
                for allocation in milestone["allocations"]:
                    if allocation["payee"] in wallet_parties:
                        edge(
                            milestones[milestone["milestoneId"]],
                            wallet_parties[allocation["payee"]],
                            "ALLOCATED_TO",
                        )

        def bounded(query, maximum=100):
            rows = list(db.scalars(query.limit(maximum + 1)))
            if len(rows) > maximum:
                raise APIError(422, "AI_CONTEXT_LIMIT", "Project exceeds this MVP context limit.")
            return rows

        tasks = bounded(select(Task).where(Task.project_id == project.id).order_by(Task.id))
        task_ids = set()
        for task in tasks:
            tid = add(
                f"task:{task.id}",
                "TASK",
                f"Revision {task.revision}; coordination status {task.status}\n"
                + task.title
                + "\n"
                + task.acceptance_criteria,
                "PROJECT_RECORD",
                task,
            )
            task_ids.add(tid)
            if task.milestone_id in milestones:
                edge(milestones[task.milestone_id], tid, "COORDINATED_BY")
            if f"party:{task.assignee_id}" in wallet_parties.values():
                edge(tid, f"party:{task.assignee_id}", "ASSIGNED_TO")
        for evidence in bounded(
            select(Evidence).where(Evidence.project_id == project.id).order_by(Evidence.id)
        ):
            inclusions = []
            proofs = db.execute(
                select(EvidenceProof, EvidenceBatch)
                .join(EvidenceBatch)
                .where(
                    EvidenceProof.evidence_id == evidence.id,
                    EvidenceBatch.project_id == project.id,
                )
                .order_by(EvidenceBatch.id)
                .limit(21)
            ).all()
            if len(proofs) > 20:
                raise APIError(422, "AI_CONTEXT_LIMIT", "Too many evidence inclusion snapshots.")
            for proof, batch in proofs:
                try:
                    verified = (
                        batch.milestone_id == evidence.milestone_id
                        and batch.contributor_wallet == evidence.contributor_wallet
                        and verify_record(evidence, proof, batch.root)
                    )
                except Exception:
                    verified = False
                inclusions.append(
                    {
                        "batchId": str(batch.id),
                        "root": batch.root,
                        "merkleProofVerified": verified,
                        "recordedAnchorStatus": batch.status,
                        "recordedAnchorTx": batch.confirmed_tx,
                        "canonicalAnchorRecheck": "Use the existing evidence proof API",
                    }
                )
            eid = add(
                f"evidence:{evidence.id}",
                "EVIDENCE",
                json.dumps(
                    {
                        "sourceId": evidence.source_id,
                        "revision": evidence.source_revision,
                        "recordHash": evidence.record_hash,
                        "contentHash": evidence.content_hash,
                        "provenance": evidence.verification_level,
                        "inclusions": inclusions,
                        "semanticContent": "Private snapshot withheld; semantic alignment unknown",
                        "humanAcceptance": "Not implied by provenance or anchoring",
                    },
                    sort_keys=True,
                ),
                evidence.verification_level,
                evidence,
            )
            if f"task:{evidence.task_id}" in task_ids:
                edge(f"task:{evidence.task_id}", eid, "HAS_EVIDENCE")
        proposals = bounded(
            select(Proposal).where(Proposal.project_id == project.id).order_by(Proposal.id)
        )
        for proposal in proposals:
            pid = add(
                f"proposal:{proposal.id}",
                "PROPOSAL",
                json.dumps(
                    {
                        "rationale": proposal.rationale,
                        "status": proposal.status,
                        "baseVersion": str(int(proposal.base_version)),
                        "changes": proposal.changes,
                    },
                    sort_keys=True,
                ),
                "ADVISORY_PROPOSAL",
                proposal,
            )
            for vote in bounded(select(Vote).where(Vote.proposal_id == proposal.id)):
                vid = add(
                    f"vote:{vote.proposal_id}:{vote.voter_id}",
                    "VOTE",
                    vote.vote + "\n" + vote.note,
                    "AUTHENTICATED_VOTE",
                    proposal,
                )
                edge(pid, vid, "HAS_ADVISORY_VOTE")
        events = bounded(
            select(DiscussionEvent)
            .where(DiscussionEvent.project_id == project.id)
            .order_by(DiscussionEvent.sequence)
        )
        for event in events:
            if issue_id is not None and event.issue_id != issue_id:
                continue
            add(f"event:{event.id}", "DISCUSSION", event.message, "USER_STATEMENT", event)
            sources[-1]["version"] = event.base_version
        # Historical preferences are explicit statements about a particular option,
        # never votes/signatures. Exclude a job's own responses on freshness checks:
        # recording the first response must not invalidate the remaining parties.
        history = (
            select(ParticipantPreference)
            .join(AnalysisJob)
            .where(
                AnalysisJob.project_id == project.id,
                AnalysisJob.status == "SUCCEEDED",
            )
        )
        if issue_id is not None:
            history = history.where(AnalysisJob.issue_id == issue_id)
        if exclude_analysis_id is not None:
            history = history.where(AnalysisJob.id != exclude_analysis_id)
        for preference in bounded(
            history.order_by(
                ParticipantPreference.analysis_id,
                ParticipantPreference.option_id,
                ParticipantPreference.participant_id,
            )
        ):
            prior = db.get(AnalysisJob, preference.analysis_id)
            option = next(
                (
                    o
                    for o in (prior.result.get("mediation") or {}).get("options", [])
                    if o["id"] == preference.option_id
                ),
                None,
            )
            if option is None:
                raise conflict("Historical preference has no matching option.")
            add(
                f"preference:{prior.id}:{preference.option_id}:{preference.participant_id}",
                "PREFERENCE",
                json.dumps(
                    {
                        "analysisId": str(prior.id),
                        "optionId": preference.option_id,
                        "participantId": str(preference.participant_id),
                        "decision": preference.decision,
                        "note": preference.note,
                        "option": option,
                        "financialAuthorization": False,
                    },
                    sort_keys=True,
                ),
                "AUTHENTICATED_ADVISORY_PREFERENCE",
                preference,
            )
            sources[-1]["version"] = prior.base_version
            sources[-1]["observed_at"] = preference.updated_at.isoformat()
        funded = registry.funded_snapshot(project)["milestones"]
        context = {
            "projectId": str(project.id),
            "focusIssueId": str(issue_id) if issue_id else None,
            "chainId": project.chain_id,
            "baseVersion": version,
            "manifestHash": signed.manifest_hash if signed else None,
            "sources": sources,
            "edges": edges,
            "discussionSequence": events[-1].sequence if events else 0,
            "discussion": [
                {
                    "sourceId": f"event:{e.id}",
                    "participantId": str(e.participant_id),
                    "issueId": str(e.issue_id) if e.issue_id else None,
                    "baseVersion": e.base_version,
                    "sequence": e.sequence,
                }
                for e in events
                if issue_id is None or e.issue_id == issue_id
            ],
            "participants": [{"id": str(p.user_id), "role": p.role} for p in parties],
            "protectedMilestoneIds": sorted(funded),
            "financialAuthority": "NONE; advisory analysis only",
            "estimates": {"cost": None, "schedule": None, "workload": None},
        }
        if len(json.dumps(context, ensure_ascii=False).encode()) > 100000:
            raise APIError(422, "AI_CONTEXT_LIMIT", "Authorized context exceeds 100 KB.")
        return context, digest(context)
