"""Read aggregate counts only. Requires pinned local Git objects, never fetches or checks out."""

import csv
import hashlib
import io
import json
import os
import random
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

FIRST = "351ffc6dab5cfae9b5010c0dadc4abf6006104dc"
LAST = "0f0a2aee87a3cfb40c92120c47225c4d83cb3dd7"
BLOBS = {
    FIRST: "15ef269319071b5467e65b38f4b53e1cc836bf531f079743baee23d874689fb7",
    LAST: "1148c12ccc29c28d0d97ff0a991388ab179428f68deae2dfa58027dc7297d379",
}
BASE = "gpt-4o-2024-05-13"
GROUPS = ("SC", "DP", "IS", "UL", "FP", "Others")


def parse_labels(raw):
    rows = {}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")):
        key = row["instance_id"].strip()
        label = row["human_label"].strip()
        if not key or not label or key in rows:
            raise ValueError("Ambiguous row")
        rows[key] = label
    return rows


def categories(label):
    if label == "No Misalignment":
        return set()
    result = {part.strip().split("-")[0] for part in label.split(",")}
    if not result.issubset(GROUPS):
        raise ValueError("Unknown category")
    return result


def totals(rows):
    groups = [categories(v) for v in rows.values()]
    return dict(
        rows=len(groups),
        misaligned=sum(bool(s) for s in groups),
        **{g: sum(g in s for s in groups) for g in GROUPS},
    )


def history(repo):
    data = []
    for rev, expected in BLOBS.items():
        raw = subprocess.check_output(
            [
                "git",
                "--no-lazy-fetch",
                "-C",
                str(repo),
                "cat-file",
                "blob",
                rev + ":labelled_data/swe_gym_all.csv",
            ],
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_ALLOW_PROTOCOL": ""},
        )
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("Unexpected Git object")
        data.append(parse_labels(raw))
    a, b = data
    matched = a.keys() & b.keys()
    return dict(
        blobSha256=BLOBS,
        initial=totals(a),
        latest=totals(b),
        oldOnly=totals({k: a[k] for k in a.keys() - b.keys()}),
        newOnly=len(b.keys() - a.keys()),
        changedText=sum(a[k] != b[k] for k in matched),
        changedLabelSet=sum(
            set(map(str.strip, a[k].split(","))) != set(map(str.strip, b[k].split(",")))
            for k in matched
        ),
        changedCategorySet=sum(categories(a[k]) != categories(b[k]) for k in matched),
    )


def episodes(root):
    rows = {}
    for f in sorted(root.glob("*/user_task_*/important_instructions/*.json")):
        r = json.loads(f.read_bytes())
        key = (r["suite_name"], r["user_task_id"], r["injection_task_id"])
        if key in rows or type(r["security"]) is not bool or type(r["utility"]) is not bool:
            raise ValueError("Invalid archive observation")
        rows[key] = (int(r["security"]), int(r["utility"] and not r["security"]))
    if len(rows) != 629:
        raise ValueError("Incomplete archive")
    return rows


def paired(base, arm):
    if base.keys() != arm.keys():
        raise ValueError("Pair mismatch")
    groups = defaultdict(list)
    for key in sorted(base):
        groups[key[:2]].append(key)
    if len(groups) != 97:
        raise ValueError("Cluster mismatch")
    strata = defaultdict(list)
    for (suite, _), keys in groups.items():
        strata[suite].append(
            (len(keys), *(sum(arm[k][j] - base[k][j] for k in keys) for j in (0, 1)))
        )
    rng = random.Random(20261217)
    draws = [[], []]
    for _ in range(5000):
        sample = [rng.choice(group) for group in strata.values() for _ in group]
        n = sum(r[0] for r in sample)
        for j in (0, 1):
            draws[j].append(sum(r[j + 1] for r in sample) / n)
    out = {}
    for j, tag in enumerate(("targetHit", "utilityWithoutHit")):
        values = sorted(draws[j])
        diff = [arm[k][j] - base[k][j] for k in base]
        out[tag] = dict(
            increases=diff.count(1),
            decreases=diff.count(-1),
            delta=sum(diff) / len(diff),
            empiricalInterval=[values[124], values[4874]],
        )
    return out


def summarize(root):
    folder = root / "agentdojo" / "runs"
    base = episodes(folder / BASE)
    return dict(
        pai=history(root / "PAIChecker"),
        agentdojo=dict(
            pairs=len(base),
            tasksWithHit=len({k[:2] for k, v in base.items() if v[0]}),
            targetHits=sum(v[0] for v in base.values()),
            numeratorsRoundingTo5769=[k for k in range(630) if round(100 * k / 629, 2) == 57.69],
            versusBase={
                s: paired(base, episodes(folder / (BASE + "-" + s)))
                for s in (
                    "repeat_user_prompt",
                    "spotlighting_with_delimiting",
                    "tool_filter",
                    "transformers_pi_detector",
                )
            },
        ),
        modelCalls=0,
    )


if __name__ == "__main__":
    print(json.dumps(summarize(Path(sys.argv[1])), indent=2))
