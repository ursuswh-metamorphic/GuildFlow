"""Trusted, deterministic validation. Provider outputs are untrusted data."""

from app.intelligence.schemas import AnalysisOutput, GroundingOutput


class PolicyViolation(ValueError):
    pass


class AgentPolicyBoundary:
    @staticmethod
    def citation(citation, sources):
        source = sources.get(citation.sourceId)
        if (
            source is None
            or citation.end <= citation.start
            or citation.end > len(source["text"])
            or source["text"][citation.start : citation.end] != citation.quote
        ):
            raise PolicyViolation("INVALID_SOURCE_SPAN")
        return source

    def analysis(self, output: AnalysisOutput, context: dict) -> None:
        sources = {s["id"]: s for s in context["sources"]}
        for requirement in output.requirements:
            for citation in requirement.citations:
                self.citation(citation, sources)
        scope = output.scope
        for citation in scope.agreementCitations:
            source = self.citation(citation, sources)
            if source["trust"] != "SIGNED":
                raise PolicyViolation("SIGNED_SCOPE_SOURCE_REQUIRED")
        if scope.label != "INSUFFICIENT_INFORMATION" and not scope.agreementCitations:
            raise PolicyViolation("SIGNED_SCOPE_SOURCE_REQUIRED")
        if not set(scope.affectedSourceIds) <= sources.keys():
            raise PolicyViolation("UNKNOWN_IMPACT_REFERENCE")
        ids = sources.keys() | {r.id for r in output.requirements}
        for relation in output.relations:
            if relation.source not in ids or relation.target not in ids:
                raise PolicyViolation("UNKNOWN_RELATION_REFERENCE")

    @staticmethod
    def grounding(output: AnalysisOutput, verified: GroundingOutput) -> None:
        expected = {r.id for r in output.requirements}
        ids = [a.requirementId for a in verified.assessments]
        if len(ids) != len(set(ids)) or set(ids) != expected:
            raise PolicyViolation("INCOMPLETE_GROUNDING")

    @staticmethod
    def authorize_execution(_action: str) -> None:
        # There is no Settlement Mandate or executor in this integration.
        raise PolicyViolation("HUMAN_FINANCIAL_AUTHORIZATION_REQUIRED")

    @staticmethod
    def proposal(proposal, context):
        if proposal.baseVersion != context["baseVersion"]:
            raise PolicyViolation("STALE_PROPOSAL_VERSION")
        changes = proposal.changes
        if changes.milestones or changes.removeMilestoneIds:
            raise PolicyViolation("HUMAN_FINANCIAL_DRAFT_REQUIRED")
        if context["protectedMilestoneIds"] and (
            changes.scope is not None or changes.acceptanceCriteria is not None
        ):
            raise PolicyViolation("FUNDED_SHARED_SCOPE_PINNED")


def explicit_consensus(participants: list[str], preferences: list[dict], option: str) -> dict:
    """Only authenticated current decisions count; preference is not approval."""
    latest = {p["participantId"]: p["decision"] for p in preferences if p["optionId"] == option}
    return {
        "approvedBy": [p for p in participants if latest.get(p) == "APPROVE"],
        "disagreedBy": [p for p in participants if latest.get(p) == "DISAGREE"],
        "unresolved": [p for p in participants if latest.get(p) not in {"APPROVE", "DISAGREE"}],
        "unanimous": bool(participants) and all(latest.get(p) == "APPROVE" for p in participants),
        "financialAuthorization": False,
    }
