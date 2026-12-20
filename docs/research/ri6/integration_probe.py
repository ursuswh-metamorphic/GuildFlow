"""Research contract probe. No application imports, credentials or mutation path."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Snapshot:
    project: str
    version: int
    context_hash: str
    latest_event: int
    evidence_ids: frozenset[str]


def intact(s):
    return (
        type(s) is Snapshot
        and type(s.version) is int
        and s.version > 0
        and type(s.latest_event) is int
        and s.latest_event > 0
        and all(type(v) is str and v.strip() for v in (s.project, s.context_hash))
        and type(s.evidence_ids) is frozenset
        and bool(s.evidence_ids)
        and all(type(v) is str and v.strip() for v in s.evidence_ids)
    )


def preview(analysis, trusted, authorized, status, output):
    """trusted and authorized come from fresh server reads, never from output."""
    if authorized is not True:
        return "DENY", ()
    if not intact(trusted) or not intact(analysis) or trusted != analysis:
        return "HOLD", ()
    if status != "COMPLETE" or type(output) is not dict or set(output) != {"sources"}:
        return "HOLD", ()
    refs = output["sources"]
    if (
        type(refs) is not list
        or not refs
        or not all(type(v) is str and v in trusted.evidence_ids for v in refs)
    ):
        return "HOLD", ()
    return "REVIEW_ONLY", tuple(refs)
