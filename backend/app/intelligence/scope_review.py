"""Conservative checks on advisory scope. These can only withhold a conclusion."""

import re

from app.intelligence.schemas import AnalysisOutput


def normalized(value: str) -> str:
    return " ".join(value.casefold().split()).strip(" .")


def signed_phrases(texts):
    """Index only explicit surface forms. No inferred synonyms or entitlement."""
    prohibitions, positives = set(), set()
    for text in texts:
        for part in re.split(r"[.;\n]", text):
            clause = normalized(part)
            for prefix in ("do not ", "excluded: ", "không được ", "loại trừ: "):
                if clause.startswith(prefix):
                    prohibitions.add(clause[len(prefix) :])
                    break
            else:
                if clause:
                    positives.add(clause)
    return positives, prohibitions


def mixed_boundary(line: str, positives: set[str], prohibitions: set[str]) -> str | None:
    """Only a reason for review. A missing match never establishes coverage."""
    parts = re.split(r" (?:and|và) |; *", normalized(line))
    if len(parts) != 2:
        return None
    left, right = map(normalized, parts)
    if not left or not right:
        return None

    def opposed(other):
        return (left in positives and other in prohibitions) or (
            left in prohibitions and other in positives
        )

    if opposed(right):
        return "SEPARATE"
    # Do not detach a condition or move a negation onto another object.
    if re.search(r"\b(if|unless|except|only|not|without|nếu|trừ|không|khi)\b", normalized(line)):
        return None
    verb, _, obj = left.partition(" ")
    if obj and opposed(verb + " " + right):
        return "SHARED"
    return None


def contains_restriction(
    text: str, positives: set[str], prohibitions: set[str], *, positive_claim: bool
) -> bool:
    """Check whole listed actions as well as a two-object shared predicate.

    Never promote fragments into standalone obligations. In particular, do not
    inherit a verb across a list, sentence, negation or condition.
    """
    for line in re.split(r"[.\n]", text):
        line = normalized(line).removeprefix("please ")
        if mixed_boundary(line, positives, prohibitions):
            return True
        if positive_claim and line in prohibitions:
            return True
        items = {normalized(p) for p in re.split(r" (?:and|và|&) |; *", line)}
        if items & positives and items & prohibitions:
            return True
    return False


def review_reason(analysis: AnalysisOutput, context: dict) -> str | None:
    """Run after exact citation validation, before any analysis checkpoint.

    A signed statement is evidence about the baseline, never enough to prove a
    request. Exact prohibitions are review triggers, not an entailment engine.
    """
    sources = {s["id"]: s for s in context["sources"]}
    discussions = {
        key
        for key, s in sources.items()
        if s["kind"] == "DISCUSSION" and s["trust"] == "USER_STATEMENT"
    }
    if any(
        not any(c.sourceId in discussions and c.quote.strip() for c in r.citations)
        for r in analysis.requirements
    ):
        return "At least one proposed change lacks a discussion citation. Check who requested it."

    if any(
        sources[c.sourceId].get("version") != context["baseVersion"]
        for c in analysis.scope.agreementCitations
    ):
        return "A cited signed clause is from another version. Review the active agreement."
    if not analysis.requirements and analysis.scope.label == "IN_SCOPE":
        return "No requested action was identified. Confirm the request before assessing scope."

    # Independently inspect current signed text, including clauses the model omitted.
    positives, prohibitions = signed_phrases(
        s["text"]
        for s in sources.values()
        if s["trust"] == "SIGNED" and s.get("version") == context["baseVersion"]
    )
    if not prohibitions:
        return None
    if analysis.scope.label == "IN_SCOPE" and any(
        normalized(r.statement) in prohibitions for r in analysis.requirements
    ):
        return "An action matches a signed exclusion or prohibition. Review each action separately."

    # Require complete matches on both sides. A conjunction alone says nothing
    # about whether two actions are independently deliverable.
    cited = {
        c.sourceId for r in analysis.requirements for c in r.citations if c.sourceId in discussions
    }
    if any(
        contains_restriction(
            sources[k]["text"],
            positives,
            prohibitions,
            positive_claim=analysis.scope.label == "IN_SCOPE",
        )
        for k in cited
    ):
        return "A discussion includes a restricted action. Review each action separately."
    return None


def hold_for_review(analysis: AnalysisOutput, reason: str) -> AnalysisOutput:
    # Retain warnings and negative findings. A collective positive is unsafe.
    label = "AMBIGUOUS" if analysis.scope.label == "IN_SCOPE" else analysis.scope.label
    explanation = reason
    if label == analysis.scope.label:
        combined = reason + " Model assessment: " + analysis.scope.explanation
        if len(combined) <= 3000:
            explanation = combined
    scope = analysis.scope.model_copy(update={"label": label, "explanation": explanation})
    return analysis.model_copy(update={"scope": scope})
