"""T2 counterfactuals. All observations and cutoffs are synthetic integer ticks."""

import json
from dataclasses import asdict, dataclass

from app.intelligence.graph import digest, impact_paths


@dataclass(frozen=True)
class Link:
    source: str
    target: str
    kind: str
    revision: str
    effective: int = 1
    observed: int = 1
    version: int = 2
    basis: str = "PROJECT_RECORD"
    supersedes: str | None = None
    funded: bool = False


HISTORY = (
    Link("root", "locked", "CONTAINS", "a", version=1, basis="SIGNED", funded=True),
    Link("locked", "p1", "ALLOCATED_TO", "b", version=1, basis="SIGNED", funded=True),
    Link("root", "abandoned", "CONTAINS", "c", version=1, basis="SIGNED"),
    Link("root", "active", "CONTAINS", "d", basis="SIGNED"),
    Link("active", "p2", "ASSIGNED_TO", "e"),
    Link("active", "p3", "ASSIGNED_TO", "f", effective=4, observed=7, supersedes="e"),
    Link("active", "next", "DEPENDS_ON", "g", effective=9, observed=3, basis="CONFIRMED"),
    Link("root", "p3", "RELATES_TO", "h", basis="HYPOTHESIS"),
    Link("active", "speculative", "DEPENDS_ON", "i", basis="SUPPORTED_CANDIDATE"),
    Link("root", "denied", "CONTAINS", "j", basis="REJECTED"),
    Link("active", "pr", "EVIDENCE_FOR", "k"),
    Link("pr", "p4", "ASSIGNED_TO", "l"),
    Link("active", "duplicate", "DUPLICATES", "m"),
    Link("active", "conflict", "CONTRADICTS", "n"),
)
QUERIES = (
    # as effective, as observed, expected obligations and parties
    (5, 5, {"active", "locked"}, {"p1", "p2"}),
    (5, 7, {"active", "locked"}, {"p1", "p3"}),
    (3, 7, {"active", "locked"}, {"p1", "p2"}),
    (9, 9, {"active", "locked", "next"}, {"p1", "p3"}),
)
PROPAGATE = {"CONTAINS", "DEPENDS_ON", "ALLOCATED_TO", "ASSIGNED_TO"}
RECORD = {"SIGNED", "PROJECT_RECORD", "CONFIRMED"}


def select(history, effective, observed, mode):
    if mode == "raw":
        return list(history)
    records = [r for r in history if r.basis in RECORD and r.kind in PROPAGATE]
    if mode == "version":
        return [r for r in records if r.version == 2]
    if mode != "temporal":
        raise ValueError("Unknown mode")
    index = {r.revision: r for r in history}
    if len(index) != len(history):
        raise ValueError("Duplicate revision")
    active = [
        r
        for r in records
        if (r.version == 2 or (r.funded and r.basis == "SIGNED"))
        and r.effective <= effective
        and r.observed <= observed
    ]
    retired = set()
    for row in active:
        if row.supersedes is None:
            continue
        prior = index.get(row.supersedes)
        if (
            prior is None
            or prior.funded
            or prior.basis != row.basis
            or prior.kind != row.kind
            or prior.source != row.source
            or prior.observed >= row.observed
            or prior.effective > row.effective
            or prior.revision in retired
            or prior.version != row.version
        ):
            raise ValueError("Invalid replacement")
        retired.add(prior.revision)
    return [r for r in active if r.revision not in retired]


def trial():
    nodes = [{"id": v} for v in sorted({v for r in HISTORY for v in (r.source, r.target)})]
    rows = []
    for t, seen, obligations, parties in QUERIES:
        for mode in ("raw", "version", "temporal"):
            links = select(HISTORY, t, seen, mode)
            paths = impact_paths(nodes, [asdict(r) for r in links], ["root"])
            found = {p["sourceId"] for p in paths}
            people = {v for v in found if v in {"p1", "p2", "p3", "p4"}}
            # Independently authored path oracle, separate from select().
            expected = {"locked": ["a"], "p1": ["a", "b"], "active": ["d"]}
            if "p2" in parties:
                expected["p2"] = ["d", "e"]
            else:
                expected["p3"] = ["d", "f"]
            if "next" in obligations:
                expected["next"] = ["d", "g"]
            rows.append(
                dict(
                    effective=t,
                    observed=seen,
                    mode=mode,
                    missedObligations=sorted(obligations - found),
                    missedParties=sorted(parties - found),
                    extraParties=sorted(people - parties),
                    extraOther=sorted(found - people - obligations),
                    invalidWitnesses=[
                        p["sourceId"]
                        for p in paths
                        if [e["revision"] for e in p["path"]] != expected.get(p["sourceId"])
                    ],
                    witnesses={p["sourceId"]: [e["revision"] for e in p["path"]] for p in paths},
                )
            )
    return dict(
        historyHash=digest([asdict(r) for r in HISTORY]),
        trials=rows,
        calls=0,
        mayChangeAgreement=False,
    )


if __name__ == "__main__":
    print(json.dumps(trial(), indent=2))
