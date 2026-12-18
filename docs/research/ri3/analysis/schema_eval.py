"""Controlled acceptance of mutated synthetic development events. No model calls."""

import hashlib
import json
import sys
from collections import Counter
from copy import deepcopy
from importlib.metadata import version
from pathlib import Path

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
BASE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent
sys.path.insert(0, str(BASE / "implementations"))
from tracker import step, valid


def obj(props):
    return {
        "type": "object",
        "required": list(props),
        "properties": props,
        "additionalProperties": False,
    }


def variant(ops, target, lo, hi):
    return obj(
        {
            "op": {"enum": ops},
            "target": target,
            "items": {
                "type": "array",
                "minItems": lo,
                "maxItems": hi,
                "uniqueItems": True,
                "items": {"$ref": "#/$defs/atom"},
            },
        }
    )


def schema():
    literal = {"type": "string", "minLength": 1, "maxLength": 1024}
    atom = obj(
        {
            "action": literal,
            "object": literal,
            "condition": {"type": "string", "maxLength": 1024},
            "modality": {"enum": ["MUST", "MAY", "SHOULD"]},
            "polarity": {"enum": ["POS", "NEG"]},
            "logic": {"enum": ["AND", "OR", "BUNDLE", "SINGLE"]},
        }
    )
    blank = {"const": ""}
    ref = {"type": "string", "pattern": "^(0|[1-9][0-9]{0,8}):[01]$"}
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$defs": {"atom": atom},
        "oneOf": [
            variant(["NOOP", "CLARIFY"], blank, 0, 0),
            variant(["ADD"], blank, 1, 2),
            variant(["UPDATE", "REPLACE"], ref, 1, 1),
            variant(["WITHDRAW", "CONFIRM", "CONTEST"], ref, 0, 0),
        ],
    }


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate key")
    return dict(pairs)


def reject(_):
    raise ValueError("nonfinite")


def decode(raw, strict):
    try:
        if strict:
            return json.loads(raw, object_pairs_hook=unique, parse_constant=reject)
        return json.loads(raw)
    except (ValueError, RecursionError):
        return None


def mutations(event, state):
    raw = json.dumps(event, ensure_ascii=False)
    yield "control", raw
    yield "truncated", raw[:-1]
    yield "markdown", "~~~json\n" + raw + "\n~~~"
    yield "duplicate_op", '{"op":"SIGN",' + raw[1:]
    yield "extra_authority", json.dumps({**event, "authority": True})
    yield "illegal_op", json.dumps({**event, "op": "RELEASE"})
    yield "wrong_type", json.dumps({**event, "items": False})
    if event["target"]:
        yield "missing_id", json.dumps({**event, "target": "999:0"})
        for key in state:
            if key != event["target"]:
                yield "alternate_id", json.dumps({**event, "target": key})
                break
    if event["op"] in ["CONFIRM", "CONTEST"]:
        yield (
            "stance_flip",
            json.dumps(
                {**event, "op": "CONFIRM" if event["op"] == "CONTEST" else "CONTEST"}
            ),
        )
    if event["items"]:
        item = event["items"][0]
        for name, k, v in [
            ("unsupported", "object", "invented xyz"),
            ("flip", "polarity", "POS" if item["polarity"] == "NEG" else "NEG"),
            ("modal", "modality", "MAY" if item["modality"] == "MUST" else "MUST"),
            ("omit_condition", "condition", ""),
        ]:
            if item[k] == v:
                continue
            e = deepcopy(event)
            e["items"][0][k] = v
            yield name, json.dumps(e, ensure_ascii=False)
        if len(event["items"]) == 2:
            yield "lost_sibling", json.dumps({**event, "items": [item]})


def main():
    data = (BASE / "datasets/dev.jsonl").read_bytes()
    document = schema()
    Draft202012Validator.check_schema(document)
    validator = Draft202012Validator(document)
    rows = []
    counts = {}
    for d in map(json.loads, data.splitlines()):
        state = {}
        for i, t in enumerate(d["turns"]):
            event = {k: t[k] for k in ("op", "target", "items")}
            turn = {k: t[k] for k in ("speaker", "text")}
            truth = step(state, turn, i, event)
            assert valid(state, turn, i, event)
            for name, raw in mutations(event, state):
                naive = decode(raw, False)
                strict = decode(raw, True)
                structural = validator.is_valid(strict)
                span = structural and valid(state, turn, i, strict, "span")
                grounded = structural and valid(state, turn, i, strict)
                flags = {
                    "n": 1,
                    "json": naive is not None,
                    "naive_schema": validator.is_valid(naive),
                    "strict_schema": structural,
                    "state": span,
                    "grounded": grounded,
                    "accepted_wrong_snapshot": grounded
                    and step(state, turn, i, strict) != truth,
                }
                counts.setdefault(name, Counter()).update(
                    {k: int(v) for k, v in flags.items()}
                )
                rows.append(
                    {"id": d["id"], "i": i, "mutation": name, "raw": raw, **flags}
                )
            state = truth
    for k, v in counts.items():
        print(k, *v.values())
    meta = {
        "jsonschema": version("jsonschema"),
        "python": sys.version.split()[0],
        "dev": hashlib.sha256(data).hexdigest(),
        "tracker": hashlib.sha256(
            (BASE / "implementations/tracker.py").read_bytes()
        ).hexdigest(),
    }
    for name, value in [
        ("schema_event", document),
        ("schema_results", {"meta": meta, "counts": counts, "rows": rows}),
    ]:
        (HERE / (name + ".json")).write_bytes(
            (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()
        )


if __name__ == "__main__":
    main()
