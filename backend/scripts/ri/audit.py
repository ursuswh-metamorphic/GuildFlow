"""H8. Independent structural warnings. Does not attempt to synthesize missing text."""

import json
import re
from collections import Counter

from scripts.ri.dataset import ROOT, load, save
from scripts.ri.discourse import run
from scripts.ri.inventory import inventory
from scripts.ri.scoring import norm


def warnings(messages, items):
    alarms = set()
    represented = set()
    for item in items:
        spans = item["spans"]
        represented.update(s[0] for s in spans)
        tokens = norm(item["text"]).split()
        if len(tokens) < 2:
            alarms.add("fragment")
        if set(tokens) & {"and", "then", "và"}:
            alarms.add("residual-coordination")
        if any(re.search(r"[.?!]\s", messages[m][a:b]) for m, a, b in spans):
            alarms.add("sentence-crossing")
    if len(represented) < len(messages):
        alarms.add("unaccounted-turn")
    shapes = Counter(re.sub(r"\d+", "#", norm(m)) for m in messages)
    if max(shapes.values(), default=0) > 1:
        alarms.add("repetition")
    return sorted(alarms)


def audit():
    run()  # check frozen discourse fixture
    data, labels = load()
    groups = {"discourse": [], "development": []}
    for k, msg, expected in json.loads((ROOT / "discourse.json").read_bytes()):
        groups["discourse"].append((dict(id=k, messages=msg, clauses={}, version=1), expected))
    for c in data:
        if c["partition"] == "development":
            groups["development"].append((c, [a["text"] for a in labels[c["id"]]["atoms"]]))
    result = {}
    for group, cases in groups.items():
        counts = Counter()
        outputs = {}
        for c, expected in cases:
            items = inventory(c)
            signals = warnings(c["messages"], items)
            ok = Counter(norm(i["text"]) for i in items) == Counter(map(norm, expected))
            counts[("clean" if ok else "error") + ("Held" if signals else "Passed")] += 1
            outputs[c["id"]] = dict(exact=ok, signals=signals)
        result[group] = dict(counts=counts, outputs=outputs)
    return result


if __name__ == "__main__":
    result = audit()
    save("runs/alarms.json", result)
    print([v["counts"] for v in result.values()])
