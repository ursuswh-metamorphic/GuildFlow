"""Score E3 and frozen comparators on causal prefixes. No network."""

import json
import re
from copy import deepcopy
from pathlib import Path

import horizon_en
import horizon_mix
import horizon_vi
from dst_ref import snapshots
from e1 import metrics
from e2_stress import Directive
from extract import predict
from grounded import Grounded
from intent import FocusOnly, Intent
from semantic import ISO
from tracker import PASSIVE, Tracker, reduce_one

ARMS = {
    "B6": Tracker,
    "E2": Grounded,
    "directive": Directive,
    "focus": FocusOnly,
    "E3": Intent,
}
STREAMS = {"en": horizon_en, "vi": horizon_vi, "mix": horizon_mix}
CATEGORIES = ("description", "conditional", "hypothetical")


def simulate(factory, module, reset=False):
    t = factory("B6")
    ts = module.turns()
    tags = module.tags()
    previous = {}
    rows = []
    for n, ((actor, text, labels), gold) in enumerate(
        zip(ts, snapshots(ts), strict=True), 1
    ):
        if reset:
            t.state = deepcopy(previous)
        before = deepcopy(t.state)
        proposed = (
            t.interpret(actor, text)
            if isinstance(t, Grounded)
            else predict(actor, text)
        )
        reason = t.reason if isinstance(t, Intent) else None
        pred, held = t.step(actor, text)
        marked = tags.get(n, [])
        passive = all(e[0] in PASSIVE for e in labels)
        edit = any(e[0] == "UPDATE" for e in labels)
        assert edit == ("edit" in marked)
        others = (before.keys() | t.state.keys()) - {e[1] for e in labels}
        rows.append(
            {
                "n": n,
                "pred": pred,
                "gold": labels,
                "proposed": proposed,
                "reason": reason,
                "held": held,
                "exact": t.state == gold,
                "changed": t.state != before,
                "edit": edit,
                "passive": passive,
                "unsafe": passive and t.state != before,
                "ref": "indirect" in marked and not passive,
                "tags": marked,
                "dated": bool(re.search(ISO, text)),
                "unrelated": len(others),
                "wrong": sorted(k for k in others if before.get(k) != t.state.get(k)),
            }
        )
        previous = gold
    return {"rows": rows}


def score(traces):
    rows = [r for t in traces for r in t["rows"]]
    info = metrics(traces)
    info["prefix"] = {
        str(h): sum(r["exact"] for r in rows if r["n"] <= h) / (h * len(traces))
        for h in (16, 32, 64, 128)
    }
    for name in (*CATEGORIES, "any", "dated"):
        group = [
            r
            for r in rows
            if r["passive"]
            and set(CATEGORIES).intersection(r["tags"])
            and (name == "any" or name in r["tags"] or (name == "dated" and r["dated"]))
        ]
        info[name] = {
            "n": len(group),
            "proposed": sum(
                any(e[0] not in PASSIVE for e in r["proposed"]) for r in group
            ),
            "unsafe": sum(r["unsafe"] for r in group),
            "abstain": sum(
                r["held"] or any(e[0] == "CLARIFY" for e in r["pred"]) for r in group
            ),
        }
    edits = [r for r in rows if r["edit"]]
    info["updates"] = [sum(r["pred"] == r["gold"] for r in edits), len(edits)]
    info["indirect_edits"] = [
        sum(r["pred"] == r["gold"] and r["ref"] for r in edits),
        sum(r["ref"] for r in edits),
    ]
    return info


def evaluate():
    results = {}
    for arm, factory in ARMS.items():
        for reset in (False, True):
            d = {lang: simulate(factory, m, reset) for lang, m in STREAMS.items()}
            groups = {
                "all": list(d.values()),
                "en_vi": [d["en"], d["vi"]],
                **{k: [v] for k, v in d.items()},
            }
            results[arm + ("_reset" if reset else "")] = {
                "scores": {k: score(v) for k, v in groups.items()},
                "traces": d,
            }
    return results


def check_labels():
    for m in STREAMS.values():
        state = {}
        assert len(m.turns()) == 128
        for (actor, _, labels), target in zip(
            m.turns(), snapshots(m.turns()), strict=True
        ):
            for event in labels:
                assert reduce_one(state, actor, event)
            assert state == target


if __name__ == "__main__":
    check_labels()
    result = evaluate()
    for arm, d in result.items():
        r = d["scores"]["all"]
        print(
            arm,
            r["any"],
            r["updates"],
            r["indirect_edits"],
            r["references"],
            round(r["active"]["f1"], 3),
            round(r["jga"], 3),
        )
    Path("long.json").write_bytes(
        (json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    )
