"""Development-only structure prior. Diagnostic, never provided to the extractor."""

import json
from collections import Counter, defaultdict

from test_dataset import records


def shape_prior():
    pos = defaultdict(Counter)
    for row in records("development", "labels"):
        for i, events in enumerate(row["events"]):
            pos[i][tuple(event["op"] for event in events)] += 1
    for split in ("validation", "test"):
        turns = hits = empty = 0
        for row in records(split, "labels"):
            for i, events in enumerate(row["events"]):
                op = tuple(event["op"] for event in events)
                # The only available input at inference is the elapsed turn index.
                guess = max(pos[i], key=lambda k: (pos[i][k], k)) if pos[i] else ()
                hits += guess == op
                empty += not op
                turns += 1
        yield {
            "split": split,
            "turns": turns,
            "position_exact_op": hits,
            "always_empty": empty,
        }


if __name__ == "__main__":
    print(json.dumps(list(shape_prior()), indent=2))
