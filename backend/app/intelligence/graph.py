"""Minimal temporal obligation/evidence graph; inference never supplies authority."""

import json
from collections import deque
from dataclasses import asdict, dataclass
from hashlib import sha256


def digest(value: dict) -> str:
    return sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    ).hexdigest()


@dataclass(frozen=True)
class Source:
    id: str
    kind: str
    text: str
    trust: str
    version: str
    effective_at: str | None
    observed_at: str


@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    kind: str
    provenance: str


def impact_paths(sources: list[dict], edges: list[dict], seeds: list[str]) -> list[dict]:
    """Bounded BFS, using stored direction, with deterministic shortest path witnesses.

    Structural context edges point from obligation to affected task/party/evidence.
    DEPENDS_ON is inverted by the context builder: prerequisite -> dependent.
    Model edges, when permitted, remain explicitly labelled MODEL_CANDIDATE.
    """
    known = {s["id"] for s in sources}
    if not set(seeds) <= known:
        raise ValueError("Unknown impact seed")
    adjacency: dict[str, list[dict]] = {}
    for edge in edges:
        if edge["source"] not in known or edge["target"] not in known:
            raise ValueError("Unknown edge reference")
        adjacency.setdefault(edge["source"], []).append(edge)
    seen = set(seeds)
    queue = deque((seed, []) for seed in sorted(set(seeds)))
    output = []
    while queue:
        node, path = queue.popleft()
        for edge in sorted(adjacency.get(node, []), key=lambda e: (e["target"], e["kind"])):
            target = edge["target"]
            if target in seen:
                continue
            seen.add(target)
            next_path = [*path, edge]
            output.append(
                {
                    "sourceId": target,
                    "level": "DIRECT" if len(next_path) == 1 else "INDIRECT",
                    "path": next_path,
                }
            )
            queue.append((target, next_path))
    return output


def source_dict(source: Source) -> dict:
    return asdict(source)


def candidate_graph(context, analysis, grounding):
    """Keep candidate nodes and relations visibly distinct from stored project links."""
    states = {a.requirementId: a.status for a in grounding.assessments}
    nodes, edges = list(context["sources"]), list(context["edges"])
    for requirement in analysis.requirements:
        nodes.append(
            {
                "id": requirement.id,
                "kind": "REQUIREMENT_CANDIDATE",
                "text": requirement.statement,
                "trust": "MODEL_CANDIDATE",
                "version": context["baseVersion"],
                "grounding": states[requirement.id],
                "effective_at": None,
                "observed_at": None,
            }
        )
        for citation in requirement.citations:
            edges.append(
                vars(
                    Edge(
                        citation.sourceId, requirement.id, "EXTRACTED_CANDIDATE", "MODEL_CANDIDATE"
                    )
                )
            )
    for relation in analysis.relations:
        # A depends on B means changes to B may affect A.
        source, target = (
            (relation.target, relation.source)
            if relation.kind == "DEPENDS_ON"
            else (relation.source, relation.target)
        )
        edges.append(vars(Edge(source, target, relation.kind, "MODEL_CANDIDATE")))
    return {"nodes": nodes, "edges": edges}
