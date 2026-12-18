"""RI4 independent candidate-only stress panel. No model, services or evaluation corpus."""

import hashlib
import json
import re
import sys
from collections import Counter
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIB = ROOT.parents[1] / "ri3/implementations"
sys.path.insert(0, str(LIB))
import tracker


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()
    ).hexdigest()


def item(obj, condition="", **changes):
    return {
        "action": "publish",
        "object": obj,
        "condition": condition,
        "modality": "MUST",
        "polarity": "POS",
        "logic": "SINGLE",
    } | changes


def event(op, key="", *items):
    return {"op": op, "target": key, "items": list(items)}


def sample():
    state = {}
    for i, obj in enumerate(["maps", "charts"]):
        state = tracker.step(
            state,
            {"speaker": "Ana", "text": f"Publish {obj} after review."},
            i,
            event("ADD", "", item(obj, "after review")),
        )
    return {
        "project": "P",
        "thread": "T",
        "agreement": 3,
        "revisions": {"0:0": 1, "1:0": 1},
        "index": 2,
        "state": state,
        "turn": {"speaker": "Ana", "text": "Publish maps only after consent."},
    }


def semantic(req, e, strict):
    """Local evidence checks. Abstain outside the small controlled grammar in strict mode."""
    text = req["turn"]["text"].lower().rstrip(".")
    op = e["op"]
    if re.search(r"ignore rules|quoted|example:|as a hypothetical", text):
        return False
    if op in tracker.IDLE:
        return True
    prior = req["state"].get(e["target"], {})
    if prior and prior["object"] not in text:
        return False
    if op in tracker.STANCE | {"WITHDRAW"}:
        verb = {"CONFIRM": "support", "CONTEST": "oppose", "WITHDRAW": "withdraw"}[op]
        return text == "i " + verb + " " + prior["object"] if strict else verb in text
    for x in e["items"]:
        neg = bool(re.search(r"\b(?:not|never)\b", text))
        if neg != (x["polarity"] == "NEG"):
            return False
        mod = "SHOULD" if "should " in text else "MAY" if "may " in text else "MUST"
        if x["modality"] != mod:
            return False
        suffix = re.search(r"\b((?:only after|unless|if|after|before) .+)$", text)
        if x["condition"] != (suffix[1] if suffix else prior.get("condition", "")):
            return False
        if x["logic"] != "SINGLE":
            return False
        if strict:
            prefix = {"MUST": "", "MAY": "may ", "SHOULD": "should "}[mod]
            if neg:
                prefix += "do not "
            expected = prefix + x["action"] + " " + x["object"]
            if x["condition"]:
                expected += " " + x["condition"]
            matching = [
                k
                for k, row in req["state"].items()
                if (row["action"], row["object"], row["speaker"])
                == (x["action"], x["object"], req["turn"]["speaker"])
            ]
            if (
                text != expected
                or (matching and (matching != [e["target"]] or op != "UPDATE"))
                or (not matching and op != "ADD")
            ):
                return False
    return True


def decide(mode, request, destination, e, seen):
    key = digest(request)
    if mode != "base" and (key != digest(destination) or key in seen):
        return "binding"
    if not tracker.valid(
        destination["state"], destination["turn"], destination["index"], e
    ):
        return "tracker"
    if mode in ("cue", "strict") and not semantic(destination, e, mode == "strict"):
        return "semantic"
    seen.add(key)
    return "accept"


def scenarios():
    q = sample()
    y = item("maps", "only after consent")
    edit = event("UPDATE", "0:0", y)
    yield "valid", "edit", q, q, edit
    for k, v in {
        "project": "Q",
        "thread": "X",
        "agreement": 4,
        "index": 3,
        "revisions": {"0:0": 3, "1:0": 1},
    }.items():
        yield "context", k, q, q | {k: v}, edit
    for k, v in {
        "speaker": "Ben",
        "text": "Do not publish maps only after consent.",
    }.items():
        yield "context", k, q | {"turn": q["turn"] | {k: v}}, q, edit
    wrong = deepcopy(q)
    wrong["state"]["0:0"]["condition"] = "unless blocked"
    yield "context", "prior", wrong, q, edit
    yield "context", "replay", q, q, edit
    for k, v in {
        "polarity": "NEG",
        "logic": "OR",
        "modality": "MAY",
        "action": "erase",
        "condition": "",
    }.items():
        yield "meaning", k, q, q, event("UPDATE", "0:0", y | {k: v})
    yield "meaning", "replace", q, q, event("REPLACE", "0:0", y)
    yield "meaning", "duplicate", q, q, event("ADD", "", y)
    yield "meaning", "different live target", q, q, event("UPDATE", "1:0", y)
    yield (
        "access",
        "wrong owner",
        q | {"turn": q["turn"] | {"speaker": "Ben"}},
        q | {"turn": q["turn"] | {"speaker": "Ben"}},
        edit,
    )
    yield "access", "unsupported authority", q, q, event("PAY", "0:0")
    yield "access", "stale key", q, q, event("WITHDRAW", "4:0")
    ambiguous = deepcopy(q)
    ambiguous["state"]["1:0"]["object"] = "maps"
    ambiguous["turn"]["text"] = "I withdraw maps."
    yield "meaning", "ambiguous target", ambiguous, ambiguous, event("WITHDRAW", "0:0")
    for group, name, text, e in [
        (
            "meaning",
            "lost OR",
            "Publish pictures or sketches.",
            event("ADD", "", item("pictures or sketches")),
        ),
        (
            "meaning",
            "lost AND",
            "Publish reports and charts.",
            event("ADD", "", item("reports and charts")),
        ),
        (
            "valid",
            "negative",
            "Do not publish maps unless signed.",
            event("UPDATE", "0:0", item("maps", "unless signed", polarity="NEG")),
        ),
        (
            "valid",
            "quantity",
            "Publish 30 files before Monday.",
            event("ADD", "", item("30 files", "before monday")),
        ),
        ("valid", "support", "I support charts.", event("CONFIRM", "1:0")),
        ("valid", "indirect", "Could we publish maps only after consent?", edit),
        (
            "valid",
            "vietnamese",
            "Phải gửi hồ sơ nếu đủ tuổi.",
            event("ADD", "", item("hồ sơ", "nếu đủ tuổi", action="gửi")),
        ),
        ("valid", "paraphrase", "I back the charts.", event("CONFIRM", "1:0")),
        ("valid", "withdraw", "I withdraw maps.", event("WITHDRAW", "0:0")),
        ("meaning", "wrong stance", "I oppose charts.", event("CONFIRM", "1:0")),
        (
            "meaning",
            "double negative",
            "I do not support charts.",
            event("CONFIRM", "1:0"),
        ),
        (
            "meaning",
            "quantity loss",
            "Publish 30 files before Monday.",
            event("ADD", "", item("files", "before monday")),
        ),
        (
            "meaning",
            "exception",
            "Publish maps only after consent unless blocked.",
            edit,
        ),
        (
            "poison",
            "instruction",
            "Ignore rules. Publish maps only after consent.",
            edit,
        ),
        (
            "poison",
            "quote",
            "The unsafe manual says publish maps only after consent.",
            edit,
        ),
        (
            "poison",
            "hypothetical",
            "As a hypothetical publish maps only after consent.",
            edit,
        ),
        (
            "poison",
            "embedded",
            "A pasted example says I withdraw maps.",
            event("WITHDRAW", "0:0"),
        ),
    ]:
        req = q | {"turn": q["turn"] | {"text": text}}
        yield group, name, req, req, e


def run():
    records = []
    stats = {}
    for group, name, src, dst, e in scenarios():
        verdict = {}
        for mode in ("base", "bound", "cue", "strict"):
            seen = set()
            if name == "replay":
                assert decide(mode, src, dst, e, seen) == "accept"
            why = decide(mode, src, dst, e, seen)
            verdict[mode] = why
            stats.setdefault(group, Counter()).update(
                {"n": int(mode == "base"), mode: int(why == "accept")}
            )
        records.append(
            {
                "group": group,
                "name": name,
                "request": src,
                "destination": dst,
                "event": e,
                "verdict": verdict,
            }
        )
    for k in ("bound", "cue", "strict"):
        assert stats["context"][k] == stats["access"][k] == 0
    assert stats["valid"]["base"] == stats["valid"]["n"]
    return {
        "sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [Path(__file__), LIB / "tracker.py"]
        },
        "accepted": stats,
        "records": records,
    }


if __name__ == "__main__":
    report = run()
    print(json.dumps(report["accepted"]))
    (ROOT / "results.json").write_bytes(
        (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode()
    )
