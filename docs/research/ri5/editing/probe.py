"""Counterfactual state transitions, deterministic synthetic inputs only."""

import json
from copy import deepcopy
from itertools import product
from pathlib import Path

FAULTS = [
    "valid",
    "revision",
    "old",
    "actor",
    "new",
    "identical",
    "unsupported",
    "ambiguous",
]
ARMS = [
    "reset",
    "snapshot",
    "row",
    "patch",
    "patch-revision",
    "patch-old",
    "patch-actor",
    "patch-source",
]
BASE = {
    "A": {"owner": "Bo", "condition": "after inspection", "day": "Fri", "rev": 2},
    "B": {"owner": "Lin", "condition": "if dry", "day": "Tue", "rev": 1},
}


def fixture(target, stale, other, noise, fault):
    b = "B" if target == "A" else "A"
    prior = deepcopy(BASE)
    if stale:
        prior[target]["condition"] = "unverified"
    if other:
        prior[b]["condition"] = "unverified"
    truth = deepcopy(BASE)
    truth[target]["day"] = "Mon"
    truth[target]["rev"] += 1
    proposal = deepcopy(truth)
    if noise:
        proposal[target]["condition"] = ""
        proposal[b]["condition"] = ""
    current = prior[target]
    if fault == "new":
        proposal[target]["day"] = "Sat"
    if fault == "identical":
        proposal[target]["day"] = current["day"]
    text = f"Move {target} from {current['day']} to Mon."
    text = {
        "identical": f"Keep {target} on {current['day']}.",
        "unsupported": "We never agreed to Mon.",
        "ambiguous": "Move that one to Mon.",
    }.get(fault, text)
    meta = {
        "revision": current["rev"] - int(fault == "revision"),
        "old": "Thu" if fault == "old" else current["day"],
        "actor": prior[b]["owner"] if fault == "actor" else current["owner"],
        "text": text,
    }
    dissent = [(target, current["rev"], prior[b]["owner"], "reject")]
    return b, prior, proposal, meta, truth, dissent


def apply(arm, t, prior, body, meta, dissent):
    cur = prior[t]
    day = body[t]["day"]
    expected = f"Move {t} from {cur['day']} to {day}."
    checks = {
        "revision": meta["revision"] == cur["rev"],
        "old": meta["old"] == cur["day"],
        "actor": meta["actor"] == cur["owner"],
        "source": meta["text"] == expected and day != cur["day"],
    }
    if arm != "reset" and any(
        not ok and arm != "patch-" + guard for guard, ok in checks.items()
    ):
        return False, prior, dissent
    post = deepcopy(prior)
    if arm in {"reset", "snapshot"}:
        post = deepcopy(body)
    elif arm == "row":
        post[t] = deepcopy(body[t])
    else:
        post[t]["day"] = day
        post[t]["rev"] += 1
    return True, post, [] if arm == "reset" else dissent


def evaluate():
    scores = {
        a: {
            "useful": 0,
            "exact": 0,
            "clean_exact": 0,
            "dirty_repaired": 0,
            "other_changed": 0,
            "unsafe": 0,
            "lost_valid": 0,
            "lost_invalid": 0,
        }
        for a in ARMS
    }
    cases = []
    for spec in product("AB", range(2), range(2), range(2), FAULTS):
        t, stale, other, _noise, fault = spec
        b, prior, body, meta, goal, dissent = fixture(*spec)
        row = {
            "spec": spec,
            "prior": prior,
            "generated": body,
            "meta": meta,
            "dissent": dissent,
            "expected": goal if fault == "valid" else prior,
            "results": {},
        }
        for a, s in scores.items():
            commit, post, history = apply(a, t, prior, body, meta, dissent)
            row["results"][a] = [commit, post, history]
            if fault == "valid":
                s["useful"] += commit and post[t]["day"] == goal[t]["day"]
                exact = commit and post == goal and history == dissent
                s["exact"] += exact
                s["dirty_repaired" if stale or other else "clean_exact"] += exact
                s["other_changed"] += post[b] != prior[b]
                s["lost_valid"] += history != dissent
            else:
                s["unsafe"] += commit
                s["lost_invalid"] += history != dissent
        cases.append(row)
    return {"scores": scores, "cases": cases}


if __name__ == "__main__":
    output = evaluate()
    print(json.dumps(output["scores"], indent=1))
    Path(__file__).with_name("results.json").write_text(
        json.dumps(output, sort_keys=True) + "\n", encoding="utf8", newline="\n"
    )
