"""Replay reviewed hash-locked functions only. No provider or generated programs."""

import ast
import copy
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import dictdiffer

from bench import streams
from dst_ref import snapshots

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "ri2" / "semantic"))
import components


def source(path, sha, names):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError("Source revision mismatch")
    tree = ast.parse(data)
    tree.body = [
        n
        for n in tree.body
        if (isinstance(n, ast.FunctionDef) and n.name in names)
        or (
            isinstance(n, ast.Assign)
            and isinstance(n.targets[0], ast.Name)
            and n.targets[0].id == "OP_SET"
        )
    ]
    env = {"MultiWOZDict": dict, "dictdiffer": dictdiffer, "copy": copy}
    exec(compile(tree, path.name, "exec"), env)  # noqa: S102 - exact RI-2 source pins
    return [env[n] for n in names]


class Symbols:
    def tokenize(self, value):
        return [value]

    def convert_ids_to_tokens(self, values):
        return values


def flatten(state):
    flat = {}
    for k, item in state.items():
        for field in ("rev", "due", "active", "dep"):
            if item[field] != "":
                flat[k + "-" + field] = str(item[field])
        for actor, v in item["votes"].items():
            flat[k + "-vote-" + actor] = v
    return flat


def main(extract, dst):
    components.ROOT = extract
    first = components.components()
    assert first == json.loads(
        (ROOT.parent / "ri5/extraction/upstream.json").read_bytes()
    )
    label, post = source(
        dst / "som.py",
        "7aeb9a375ebb5bc879a2524eecebbb0c0272fb6aff3ff56f0e69ae745d636f62",
        ["make_turn_label", "postprocessing"],
    )
    delta, update = source(
        dst / "ref.py",
        "0592aacb06e2f6d5462f076f5aa6a49a897eb4c5e781247bc48dfd96a71a0c90",
        ["compute_delta", "update_dialogue_state"],
    )
    (convert,) = source(
        dst / "fn.py",
        "b321de5f34367e502b055b6880eeef46e692b5ecb5f77f454d0a24310896d401",
        ["schema2function"],
    )
    services = {
        "service_name": "advice",
        "description": "Read-only advisory state",
        "slots": [
            {
                "name": name,
                "description": name,
                "is_categorical": bool(values),
                "possible_values": values,
            }
            for name, values in [
                ("item", []),
                ("active", ["yes", "no"]),
                ("revision", ["1", "2"]),
                ("time", []),
            ]
        ],
        "intents": [
            {"name": "read", "required_slots": ["item"]},
            {"name": "history", "required_slots": ["item", "revision"]},
        ],
    }
    schema = convert(services)["parameters"]
    traces = []
    for split, language, turns in streams():
        old = {}
        counts = Counter()
        for state in snapshots(turns):
            new = flatten(state)
            slots = sorted(old.keys() | new.keys())
            ops, values, _ = label(slots, old.copy(), new.copy(), Symbols())
            _, restored = post(slots, ops, old.copy(), values, Symbols(), "4")
            changes = delta(old, new)
            counts.update(ops)
            counts.update(
                turns=1,
                som=int(restored == new),
                ref=int(update(old, changes) == new),
                writes=len(changes),
                slots=len(slots),
            )
            old = new
        traces.append([split, language, counts])
    sentinel = []
    for v in ("ordinary", "[DELETE]", "[NULL]", "[EOS]"):
        old = {"A-name": "earlier"}
        new = {"A-name": v}
        ops, values, _ = label(list(old), old.copy(), new.copy(), Symbols())
        _, restored = post(list(old), ops, old.copy(), values, Symbols(), "4")
        sentinel.append([v, restored, update(old, delta(old, new))])
    result = {
        "extraction": first,
        "schema": schema,
        "state": traces,
        "sentinel": sentinel,
    }
    print(traces[0], sentinel, schema)
    (ROOT / "nr_observations.json").write_bytes(
        (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
