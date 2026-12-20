"""Oracle event replay. No model or remote resources."""

import json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from bench import streams


def digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def join(rows):
    # Version table, relationship table, actor-position table.
    versions = defaultdict(list)
    edges = {}
    positions = {}
    for n, actor, op, k, value in rows:
        if op in {"CONFIRM", "REJECT", "WITHDRAW"}:
            positions[k, len(versions[k]), actor] = op
        else:
            due, active = versions[k][-1][1:] if versions[k] else ("", True)
            if op == "DEPEND":
                edges[k] = value
            if op in {"ADD", "UPDATE"}:
                due = value
            if op in {"CANCEL", "RESTORE"}:
                active = op == "RESTORE"
            versions[k].append((n, due, active))

    def project(k):
        return (
            versions[k],
            {
                a: v
                for (target, rev, a), v in positions.items()
                if target == k and rev == len(versions[k]) and v != "WITHDRAW"
            },
        )

    return {
        k: (project(k), (edges[k], project(edges[k])) if k in edges else None)
        for k in versions
    }


def graph(rows, drop=""):
    # Event nodes linked by temporal predecessor, item dependency and speaker.
    nodes = {}
    latest = {}
    parent = {}
    stance = defaultdict(dict)
    for n, actor, op, k, value in rows:
        if op in {"CONFIRM", "REJECT", "WITHDRAW"}:
            if op == "WITHDRAW":
                stance[k].pop(actor, None)
            elif drop != "speaker":
                stance[k][actor] = op
            continue
        if drop != "reset":
            stance[k].clear()
        prev = latest.get(k)
        due, active = nodes[prev][1:] if prev else ("", True)
        if op == "DEPEND" and drop != "dependency":
            parent[k] = value
        nodes[n] = (
            prev if drop != "history" else None,
            value if op in ("UPDATE", "ADD") else due,
            op == "RESTORE" or (active and op != "CANCEL"),
        )
        latest[k] = n

    def walk(k):
        history = []
        node = latest[k]
        while node:
            previous, due, active = nodes[node]
            history.append((node, due, active))
            node = previous
        return history[::-1], stance[k]

    return {
        k: (walk(k), (parent[k], walk(parent[k])) if k in parent else None)
        for k in latest
    }


def faults(rows):
    n, a, op, k, _v = rows[0]
    return {
        "clean": rows,
        "tail": rows[:-1],
        "gap": rows[:1] + rows[2:],
        "rewrite": [(n, a, op, k, "2099-01-01"), *rows[1:]],
        "duplicate": rows + [rows[-1]],
    }


def check(rows, head, mode):
    count, h = head
    if any(r[0] != i for i, r in enumerate(rows, 1)):
        return False
    if mode == "sequence":
        return True
    return len(rows) == count and (mode == "count" or digest(rows) == h)


def run():
    output = []
    for split, lang, turns in streams():
        rows = []
        stats = Counter()
        for turn, (actor, _, events) in enumerate(turns, 1):
            for op, k, v in events:
                if k:
                    rows.append((len(rows) + 1, actor, op, k, v))
            truth = join(rows)
            for drop in ("", "speaker", "dependency", "history", "reset"):
                stats[drop or "full"] += int(graph(rows, drop) == truth)
            if turn not in (16, 32, 64, 128):
                continue
            head = (len(rows), digest(rows))
            scores = {}
            for fault, bad in faults(rows).items():
                scores[fault] = {}
                for mode in ("sequence", "count", "content"):
                    accepted = check(bad, head, mode)
                    state = graph(bad) if accepted else None
                    scores[fault][mode] = (
                        "hold"
                        if not accepted
                        else "match"
                        if state == truth
                        else "wrong"
                    )
                # Independent source is the author's original prefix, never a future turn.
                for key, source in (
                    ("archive", rows),
                    ("bad_archive", faults(rows)["rewrite"]),
                ):
                    scores[fault][key] = (
                        "restored"
                        if check(source, head, "content") and graph(source) == truth
                        else "hold"
                    )
            output.append(
                {
                    "split": split,
                    "language": lang,
                    "turn": turn,
                    "events": len(rows),
                    "head": head[1],
                    "cumulative": dict(stats),
                    "faults": scores,
                }
            )
    return output


if __name__ == "__main__":
    data = run()
    Path("mem_results.json").write_text(
        json.dumps(data, indent=1) + "\n", encoding="utf8"
    )
    for s in ("dev", "validation"):
        print(
            s,
            [
                r["cumulative"]
                for r in data
                if r["split"] == s and r["language"] == "en"
            ],
        )
    for f in data[0]["faults"]:
        print(f, Counter((m, v) for r in data for m, v in r["faults"][f].items()))
