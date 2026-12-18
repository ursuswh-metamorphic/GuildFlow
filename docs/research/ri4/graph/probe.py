"""RI4 isolated diagnostic. No database, graph service, model or test split."""

import hashlib
import importlib.util
import json
import statistics
import sys
import timeit
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[3] / "backend/app/intelligence/graph.py"
spec = importlib.util.spec_from_file_location("gf_graph", SOURCE)
graph = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = graph
spec.loader.exec_module(graph)


class Revision(NamedTuple):
    turn: int
    key: str
    revision: int
    prerequisite: str


def fixture(length, corrupt):
    """Original synthetic candidate histories. Each project contains two chains."""
    log = []

    def record(k, dep):
        rev = sum(r.key == k for r in log) + 1
        log.append(Revision(len(log) + 1, k, rev, dep))

    record("A", "")
    record("B", "")
    record("C", "A")
    record("D", "B")
    record("E", "C")
    record("F", "D")
    for _ in range(length - 8):
        record("G", "")
    record("C", "B" if not corrupt else "A")
    record("D", "A")
    return tuple(log)


def measure(log, mode):
    """For each anchor, retrieve the dependent exactly two impact steps away."""
    if mode == "mutable":
        log = tuple({r.key: r for r in log}.values())

    def answer(t, seed):
        active = {
            r.key: r for r in log if mode in ("mutable", "no_time") or r.turn <= t
        }
        if mode == "flat":
            first = {r.key for r in active.values() if r.prerequisite == seed}
            return sorted(r.key for r in active.values() if r.prerequisite in first)
        nodes = [{"id": key} for key in active]
        edges = [
            vars(graph.Edge(r.prerequisite, r.key, "DEPENDS_ON", "MODEL_CANDIDATE"))
            for r in active.values()
            if r.prerequisite and mode != "no_dep"
        ]
        hits = graph.impact_paths(nodes, edges, [seed])
        return sorted(h["sourceId"] for h in hits if len(h["path"]) == 2)

    return answer, len(json.dumps(log, separators=(",", ":")).encode())


def run():
    rows = []
    for length in (8, 16, 32, 64):
        queries = [
            (6, "A", ["E"]),
            (6, "B", ["F"]),
            (length, "A", ["F"]),
            (length, "B", ["E"]),
        ]
        for corrupt in (False, True):
            log = fixture(length, corrupt)
            for mode in ("flat", "mutable", "event", "no_time", "no_dep"):
                answer, size = measure(log, mode)

                def batch(answer=answer, queries=queries):
                    return [answer(t, s) for t, s, _ in queries]

                got = batch()
                hits = [g == y for g, (_, _, y) in zip(got, queries, strict=True)]
                assert (
                    sum(hits)
                    == (
                        {"flat": 4, "event": 4, "mutable": 2, "no_time": 2, "no_dep": 0}
                        if not corrupt
                        else {
                            "flat": 2,
                            "event": 2,
                            "mutable": 0,
                            "no_time": 0,
                            "no_dep": 0,
                        }
                    )[mode]
                )
                latency = (
                    statistics.median(timeit.repeat(batch, number=200, repeat=5))
                    * 1e6
                    / 800
                )
                rows.append(
                    {
                        "length": length,
                        "mode": mode,
                        "corrupt": corrupt,
                        "queries": queries,
                        "answers": got,
                        "hits": hits,
                        "stored_bytes": size,
                        "median_us": round(latency, 3),
                    }
                )
    return {
        "sha256": {
            p.name: hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            for p in (SOURCE, Path(__file__))
        },
        "python": sys.version,
        "rows": rows,
    }


if __name__ == "__main__":
    result = run()
    for row in result["rows"]:
        if row["length"] == 64:
            print(
                row["mode"],
                row["corrupt"],
                sum(row["hits"]),
                row["median_us"],
                row["stored_bytes"],
            )
    if sys.argv[1:] == ["--save"]:
        (HERE / "measurements.json").write_bytes(
            (json.dumps(result, indent=2) + "\n").encode()
        )
