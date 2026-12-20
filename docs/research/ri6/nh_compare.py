"""Offline same-context policy replay. Never executes predictions."""

import json
from pathlib import Path


def load(file):
    return json.loads(Path(file).read_bytes())


def replay():
    calls = load("../ri5/verification.json")
    assert [c["status"] for c in calls] == ["ok"] * 3 + ["http429"]
    proposals = load("intersection.json")
    paired = {tuple(p["id"]) for p in proposals if not p["control"]}
    assert len(paired) == 10
    items = {p["id"]: p for p in load("nv_scores.json")["rows"] if p["group"] == "old"}
    rows = []
    for p in proposals:
        if tuple(p["id"]) not in paired:
            continue
        _, s, t = p["id"]
        i = f"{s + 1}-{t + 1}-" + ("gold" if p["control"] else "substitution")
        item = items[i]
        assert p["event"] == item["ev"]
        assert item["guard"]
        batch = (t - s) % 4
        assert p["reading"] in json.loads(calls[batch]["raw"])["rows"]
        neural = p["base"]
        active = bool(item["pairs"])
        ent = item["scores"][0][1] if active else None
        alt = item["scores"][1][1] if active else None
        local = not active or ent >= 0.5
        decisions = {
            "N0": (True, False),
            "N1": (neural, True),
            "N5": (local, False),
            "N6": (local and neural, True),
        }
        for threshold in [0, 0.0001, 0.001, 0.01, 0.05, 0.1, 0.2, 0.5, 0.8, 1]:
            uncertain = active and abs(ent - alt) < threshold
            decisions[f"N7-{threshold}"] = (neural if uncertain else local, uncertain)
        rows.append(
            {
                "id": i,
                "control": p["control"],
                "action": active,
                "batch": batch,
                "ent": ent,
                "alternate": alt,
                "decisions": decisions,
            }
        )
    summary = {}
    for arm in rows[0]["decisions"]:
        passed = [r for r in rows if r["decisions"][arm][0]]
        routed = [r for r in rows if r["decisions"][arm][1]]
        batches = sorted({r["batch"] for r in routed})
        summary[arm] = {
            "valid": sum(r["control"] for r in passed),
            "valid_edits": sum(r["control"] and r["action"] for r in passed),
            "invalid": sum(not r["control"] for r in passed),
            "routed": len(routed),
            "contexts": len({r["id"].rsplit("-", 1)[0] for r in routed}),
            "batches": batches,
            "whole_batch_tokens": sum(calls[b]["usage"]["total"] for b in batches),
            "whole_batch_ms": sum(calls[b]["ms"] for b in batches),
        }
    assert len(rows) == 20
    return {"summary": summary, "decisions": rows}


if __name__ == "__main__":
    result = replay()
    print(result["summary"])
    Path("nh_results.json").write_bytes((json.dumps(result, indent=1) + "\n").encode())
