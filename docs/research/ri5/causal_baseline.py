"""Post-hoc control for the narrow single-field corruption on revision one."""

import json
from copy import deepcopy
from pathlib import Path

from causal import build, initial, scripts
from score_causal import expected


def control():
    cases = scripts()
    labels = json.loads(Path("causal_gold.json").read_bytes())
    priors = []
    for c, events in zip(cases, labels, strict=True):
        state = initial(c)
        for t in range(3):
            state, _ = expected(state, c, t, events[t])
        priors.append(state)
    jobs, _ = build(cases, priors, 3)
    correct = 0
    for i, _, p in jobs:
        state = deepcopy(p["memory"])
        for k, row in state.items():
            if row["revision"] == 1 and row["item"] == p["original"][k]["item"]:
                row["due"] = p["original"][k]["due"]
        correct += state == priors[i]
    return correct, len(jobs)


if __name__ == "__main__":
    print(control())
