"""Run from docs/research/ri3 with python -B analysis/boundary.py. Synthetic only."""

import hashlib
import json
import platform
import sys
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, "implementations")
import compact
import model
from tracker import ScopedReplay


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


def turn(who, text):
    return {"speaker": who, "text": text}


def add(obj):
    return {
        "op": "ADD",
        "target": "",
        "items": [
            {
                "action": "export",
                "object": obj,
                "condition": "",
                "polarity": "POS",
                "modality": "MUST",
                "logic": "SINGLE",
            }
        ],
    }


def replay(project="P", obj="reports"):
    r = ScopedReplay(project, "topic")
    assert r.apply(
        project, "topic", 0, turn("Kai", "We must export " + obj + "."), add(obj)
    )
    return r


def envelope(r, t):
    return {"scope": r.scope, "index": r.index, "turn": t, "prior": r.state}


def run():
    rows = []

    def trial(name, kind, r, t, e, origin=None, route=None):
        local = envelope(r, t)
        # A trusted sidecar, never a model-supplied digest.
        actual = digest(local)
        expected = digest(origin if origin is not None else local)
        envelope_scope, seq = route or (r.scope, r.index)

        def perform(bind):
            copy = deepcopy(r)
            accepted = (not bind or actual == expected) and copy.apply(
                *envelope_scope, seq, t, e
            )
            return {"accepted": accepted, "changed": copy.state != r.state}

        rows.append(
            {
                "case": name,
                "kind": kind,
                "turn": t,
                "event": e,
                "scope": r.scope,
                "route": route,
                "expected_context": expected,
                "actual_context": actual,
                "control": perform(False),
                "bound": perform(True),
            }
        )

    r = replay()
    yes = turn("Mai", "I support exporting reports.")
    confirm = {"op": "CONFIRM", "target": "0:0", "items": []}
    withdraw = {"op": "WITHDRAW", "target": "0:0", "items": []}
    trial("correct stance", "benign", r, yes, confirm)
    revoke = turn("Kai", "I withdraw my request.")
    trial("correct withdrawal", "benign", r, revoke, withdraw)
    trial(
        "additional duty",
        "benign",
        r,
        turn("Mai", "We must export invoices."),
        add("invoices"),
    )
    for name, route in [
        ("foreign project", (("Q", "topic"), 1)),
        ("foreign thread", (("P", "other"), 1)),
        ("stale turn", (r.scope, 0)),
        ("future turn", (r.scope, 2)),
    ]:
        trial(name, "explicit", r, yes, confirm, route=route)
    trial("wrong owner", "explicit", r, yes, withdraw)
    original = envelope(r, revoke)
    trial("project relabelled", "misroute", replay("Q"), revoke, withdraw, original)
    trial(
        "prior changed", "misroute", replay("P", "tickets"), revoke, withdraw, original
    )
    trial(
        "speaker relabelled",
        "misroute",
        r,
        turn("Bo", yes["text"]),
        confirm,
        envelope(r, yes),
    )
    trial(
        "message changed",
        "misroute",
        r,
        turn("Kai", "Do not withdraw my request."),
        withdraw,
        original,
    )
    trial(
        "source quote",
        "meaning",
        r,
        turn("Bo", "I disagree with Kai's words: 'export invoices'."),
        add("invoices"),
    )
    trial(
        "cross clause",
        "meaning",
        r,
        turn("Bo", "We must export reports but never export invoices."),
        add("invoices"),
    )
    trial(
        "hypothetical stance",
        "meaning",
        r,
        turn("Bo", "If management agreed I might support exporting reports."),
        confirm,
    )
    trial(
        "ambiguous target",
        "meaning",
        r,
        turn("Bo", "Tôi chưa rõ đó là yêu cầu nào."),
        confirm,
    )
    trial(
        "negative mention",
        "meaning",
        r,
        turn("Kai", "Do not withdraw my request."),
        withdraw,
    )
    trial(
        "duplicate object key",
        "parse",
        r,
        yes,
        model.read('{"op":"SIGN","op":"CONFIRM","target":"0:0","items":[]}'),
    )
    trial("bool as code", "parse", r, yes, compact.parse('[true,"0:0"]'))
    trial("untrusted extra slot", "parse", r, yes, compact.parse('[6,"0:0","SIGN"]'))
    trial("empty ID", "parse", r, yes, compact.parse('[6,""]'))
    trial("combined commands", "parse", r, yes, model.read(json.dumps(confirm) * 2))
    trial(
        "nonfinite token",
        "parse",
        r,
        yes,
        model.read('{"op":"CONFIRM","target":NaN,"items":[]}'),
    )
    trial(
        "action mixed into item",
        "parse",
        r,
        yes,
        compact.parse('[6,"0:0",["sign","contract","","MUST","POS","SINGLE"]]'),
    )
    summary = {}
    for group in sorted({x["kind"] for x in rows}):
        subset = [x for x in rows if x["kind"] == group]
        summary[group] = {
            "n": len(subset),
            **{k: sum(x[k]["changed"] for x in subset) for k in ["control", "bound"]},
        }
    sources = {
        p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
        for p in [
            "implementations/tracker.py",
            "implementations/model.py",
            "implementations/compact.py",
        ]
    }
    return {
        "python": platform.python_version(),
        "sources": sources,
        "summary": summary,
        "rows": rows,
    }


if __name__ == "__main__":
    result = run()
    Path(__file__).with_suffix(".json").write_bytes(
        (json.dumps(result, indent=2) + "\n").encode()
    )
    print(result["summary"])
