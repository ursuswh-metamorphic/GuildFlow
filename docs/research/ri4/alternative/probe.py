"""RI4 G. Development-only edit proposal probe. No model or test access."""

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "ri3" / "implementations"))
from tracker import FIELDS, step, valid


def locate(live, turn, mode):
    """Only target an item if the score has a unique winner."""
    if not live:
        return None
    if mode == "recent":
        return next(reversed(live))
    pool = {k: v for k, v in live.items() if v["speaker"] == turn["speaker"]}
    if len(pool) == 1:
        return next(iter(pool))
    if mode == "owner" or not pool:
        return None
    words = set(re.findall(r"\w+", turn["text"].lower()))

    # Inflection heuristic. An exact match and a stem hit receive the same weight.
    def rank(v):
        return sum(
            any(w == a or (len(a) >= 4 and w.startswith(a)) for w in words)
            for a in re.findall(r"\w+", v["action"] + " " + v["object"])
        )

    scores = {k: rank(v) for k, v in pool.items()}
    best = max(scores.values())
    winners = [k for k, n in scores.items() if n == best]
    return winners[0] if len(winners) == 1 else None


def propose(live, t, mode):
    key = locate(live, t, mode)
    if key is None:
        return {}
    row = {k: live[key][k] for k in sorted(FIELDS)}
    text = t["text"].lower().rstrip(".!?")
    qualifier = re.search(
        r"\b(?:after|before|by|unless|if|trước|sau khi|nếu|trừ khi) .+$", text
    )
    if qualifier:
        row["condition"] = qualifier[0]
    elif re.search("remove exception|drop exception|bỏ .*ngoại lệ", text):
        row["condition"] = ""
    if re.search(r"\b(should|advisory|nên)\b", text):
        row["modality"] = "SHOULD"
    elif re.search(r"\b(may|optional|tùy chọn)\b", text):
        row["modality"] = "MAY"
    number = re.search(r"\b\d+\b", text)
    if number and not qualifier:
        row["object"] = re.sub(r"\b\d+\b", number[0], row["object"], count=1)
    if all(v == live[key][k] for k, v in row.items()):
        return {}
    return {"target": key, "op": "UPDATE", "items": [row]}


def probe():
    source = (ROOT / "data/dev.jsonl").read_bytes()
    assert (
        hashlib.sha256(source).hexdigest()
        == json.loads((ROOT / "data/freeze.json").read_bytes())["sha256"]["dev.jsonl"]
    )
    out = {"sha256": hashlib.sha256(source).hexdigest(), "rows": [], "counts": {}}
    for mode in ("recent", "owner", "owner_action"):
        c = Counter()
        for d in map(json.loads, source.splitlines()):
            live = {}
            for i, g in enumerate(d["turns"]):
                t = {k: g[k] for k in ("speaker", "text")}
                y = {k: g[k] for k in ("op", "items", "target")}
                p = propose(live, t, mode)
                ok = valid(live, t, i, p)
                update = y["op"] == "UPDATE"
                c["updates" if update else "non_updates"] += 1
                if update:
                    c["correct_target"] += locate(live, t, mode) == y["target"]
                    c["accepted"] += ok
                    c["exact"] += ok and p == y
                    old = live[y["target"]]["logic"]
                    gold_logic = y["items"][0]["logic"]
                    c["logic_conflict"] += old != gold_logic
                    frozen = {**y, "items": [{**y["items"][0], "logic": old}]}
                    c["carry_logic_sensitivity"] += ok and p == frozen
                else:
                    c["false_updates"] += ok
                out["rows"].append(
                    {
                        "mode": mode,
                        "project": d["id"],
                        "turn": i,
                        "proposed": p,
                        "valid": ok,
                        "gold_op": g["op"],
                        "exact_update": ok and p == y,
                    }
                )
                live = step(live, t, i, y)
        out["counts"][mode] = dict(c)
    return out


if __name__ == "__main__":
    result = probe()
    print(result["counts"])
    Path(__file__).with_name("probe.json").write_bytes(
        (json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode()
    )
