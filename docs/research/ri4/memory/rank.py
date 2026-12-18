"""Conditional memory diagnostic. Run from docs/research/ri4."""

import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path[:0] = [".", "../ri3/implementations"]
from tracker import EDIT, step

from data.validate import padded

MODES = [
    "recent",
    "history",
    "summary",
    "flat",
    "latest",
    "version",
    "owner",
    "oracleOwner",
    "poisoned",
    "missing",
]


def terms(s):
    return set(re.findall(r"\w+", s.casefold()))


def rank(mode, state, links, ts, i):
    """Trusted prior replay only. oracleOwner is the sole current-op oracle."""
    t = ts[i]
    q = terms(t["text"])
    rows = []
    ids = sorted(state)
    edit = bool(
        q & terms("change move my make instead đổi thay sửa bỏ rút giờ chỉ thôi now")
    )
    ask = bool(q & terms("which nào"))
    for k in ids:
        item = state[k]
        owner = item["speaker"]
        if mode == "poisoned":
            owner = state[ids[-1 - ids.index(k)]]["speaker"]
        if (
            mode in ("owner", "poisoned", "oracleOwner")
            and (t["op"] in EDIT if mode == "oracleOwner" else edit)
            and owner != t["speaker"]
        ):
            continue
        if mode == "missing" and k == ids[0]:
            continue
        origin = int(k.split(":")[0])
        history = links[k]
        if mode == "recent" and history[-1] < i - 3:
            continue
        text = item["action"] + " " + item["object"]
        if mode != "summary":
            text += " " + item["condition"]
        stamp = origin
        if mode in ("recent", "history"):
            text = " ".join(
                ts[j]["text"] for j in history if mode == "history" or j >= i - 3
            )
            stamp = history[-1]
        if mode in ("latest", "version", "owner", "oracleOwner", "poisoned", "missing"):
            stamp = history[-1]
            if mode != "latest":
                text += " " + " ".join(ts[j]["text"] for j in history)
        overlap = len(q & terms(text))
        rows.append((overlap, stamp, k))
    rows.sort(reverse=True)
    return [] if ask else [k for _, _, k in rows]


def examine(d, final):
    ts = d["turns"]
    state = {}
    links = defaultdict(list)
    for i, t in enumerate(ts):
        if (not final or i == len(ts) - 1) and (t["target"] or t["op"] == "CLARIFY"):
            yield {
                "id": d["id"],
                "turn": i,
                "gold": t["target"],
                "cross": bool(
                    t["target"] and state[t["target"]]["speaker"] != t["speaker"]
                ),
                "pool": len(state),
                "ranks": {m: rank(m, state, links, ts, i) for m in MODES},
            }
        event = {k: t[k] for k in ("op", "target", "items")}
        old = state
        state = step(old, {"speaker": t["speaker"], "text": t["text"]}, i, event)
        for k in state:
            if k not in old or k == t["target"]:
                links[k].append(i)


def metrics(rows, m):
    pos = [r for r in rows if r["gold"]]
    amb = [r for r in rows if not r["gold"]]
    ranks = [
        r["ranks"][m].index(r["gold"]) + 1 if r["gold"] in r["ranks"][m] else 0
        for r in pos
    ]
    return {
        "n": len(pos),
        "top1": ranks.count(1),
        "top2": sum(0 < x <= 2 for x in ranks),
        "mrr": round(sum(1 / x if x else 0 for x in ranks) / len(ranks), 4),
        "amb": len(amb),
        "abstain": sum(not r["ranks"][m] for r in amb),
        "missAbstain": sum(not r["ranks"][m] for r in pos),
        "cross": sum(r["cross"] for r in pos),
        "cross1": sum(x == 1 and r["cross"] for x, r in zip(ranks, pos, strict=True)),
        "multiple": sum(r["pool"] > 1 for r in pos),
    }


def main():
    result = {}
    hashes = json.loads(Path("data/freeze.json").read_bytes())["sha256"]
    for label in ("dev", "val"):
        name = label + ".jsonl"
        data = Path("data", name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == hashes[name]
        docs = list(map(json.loads, data.splitlines()))
        for n in (0, 8, 16, 32, 64):
            rows = [r for d in docs for r in examine(padded(d, n) if n else d, bool(n))]
            summary = {m: metrics(rows, m) for m in MODES}
            result[label + str(n)] = {"rows": rows, "summary": summary}
            print(
                label, n, [(x["top1"], x["top2"], x["mrr"]) for x in summary.values()]
            )
            if n == 0:
                print(summary["owner"], summary["version"])
    Path("memory/results.json").write_bytes(
        (json.dumps(result, indent=2) + "\n").encode()
    )


if __name__ == "__main__":
    main()
