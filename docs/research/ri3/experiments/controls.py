"""Generate transparent negative controls, RI2 adapter and oracle ceilings."""

import json
import sys
import time
from pathlib import Path

from evaluate import corpus, main

sys.path.insert(0, "../ri2")
from extract import TERMS, predict


def controls(part):
    inputs = list(
        map(json.loads, Path(f"datasets/inputs/{part}.jsonl").read_bytes().splitlines())
    )
    files = []
    for arm in ["A0", "A2", "empty", "oracle"]:
        series = {}
        if arm == "oracle":
            labels = corpus(part)
        start = time.perf_counter()
        for n, row in enumerate(inputs):
            history = []
            if arm in ("A0", "A2"):
                pairs = predict(row["turns"], arm, "B5")
            for i, _ in enumerate(row["turns"]):
                event = {"op": "NOOP", "target": "", "items": []}
                if arm == "oracle":
                    g = labels[n]["turns"][i]
                    event = {k: g[k] for k in event}
                elif arm != "empty":
                    proposals = pairs[i][0]
                    if proposals:
                        first = proposals[0]
                        event.update(op=first["op"], target=first["target"])
                        if first["op"] in ("ADD", "UPDATE", "REPLACE"):
                            event["items"] = [
                                {
                                    **{k: e[k] for k in TERMS},
                                    "logic": "AND" if len(proposals) == 2 else "SINGLE",
                                }
                                for e in proposals
                            ]
                history.append({"event": event})
            series[str(n)] = history
        out = Path(f"predictions/{part}-{arm}.json")
        out.write_bytes(
            (
                json.dumps(
                    {
                        "part": part,
                        "mode": arm,
                        "rows": series,
                        "seconds": time.perf_counter() - start,
                    },
                    ensure_ascii=False,
                )
                + "\n"
            ).encode()
        )
        files.append(out)
    main(files)


if __name__ == "__main__":
    controls(sys.argv[1])
