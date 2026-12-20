"""Compare the 10 paired contexts with actual Gemini/Helium readings in RI6."""

import json
from pathlib import Path

from nv_probe import decisions


def overlap():
    inputs = json.loads(Path("intersection.json").read_bytes())
    paired = {tuple(r["id"]) for r in inputs if not r["control"]}
    data = {
        r["id"]: r
        for r in json.loads(Path("nv_scores.json").read_bytes())["rows"]
        if r["group"] == "old"
    }
    out = []
    for r in inputs:
        if tuple(r["id"]) not in paired:
            continue
        _, s, t = r["id"]
        tag = f"{s + 1}-{t + 1}-" + ("gold" if r["control"] else "substitution")
        item = data[tag]
        assert item["ev"] == r["event"]
        local = decisions(item)[1] == "pass"
        out.append(
            {
                "id": tag,
                "control": r["control"],
                "helium": r["base"],
                "plain": local,
                "both": local and r["base"],
            }
        )
    return out


if __name__ == "__main__":
    data = overlap()
    print(
        {
            m: [sum(r[m] and r["control"] == g for r in data) for g in (True, False)]
            for m in ["helium", "plain", "both"]
        }
    )
    Path("nv_overlap.json").write_bytes((json.dumps(data, indent=1) + "\n").encode())
