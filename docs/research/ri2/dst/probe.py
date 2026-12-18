"""Offline, pinned component probes. Place checkouts and SGD files together (see README)."""

import ast
import copy
import hashlib
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

import dictdiffer

root = Path(sys.argv[1])


def pinned(name, sha, code=False):
    raw = (root / name).read_bytes()
    if code:
        raw = raw.replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != sha:
        raise ValueError(name)
    return raw


def functions(name, sha, names):
    tree = ast.parse(pinned(name, sha, True))
    tree.body = [
        node
        for node in tree.body
        if (isinstance(node, ast.FunctionDef) and node.name in names)
        or (
            isinstance(node, ast.Assign)
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == "OP_SET"
        )
    ]
    env = {"copy": copy, "MultiWOZDict": dict, "dictdiffer": dictdiffer}
    # Only reviewed function bodies from exact, hash-pinned upstream files.
    exec(compile(tree, name, "exec"), env)  # noqa: S102 - reviewed functions pinned by SHA-256 above
    return [env[name] for name in names]


label, post = functions(
    "som-dst/utils/data_utils.py",
    "7aeb9a375ebb5bc879a2524eecebbb0c0272fb6aff3ff56f0e69ae745d636f62",
    ["make_turn_label", "postprocessing"],
)
delta, update = functions(
    "RefPyDST/src/refpydst/utils/dialogue_state.py",
    "0592aacb06e2f6d5462f076f5aa6a49a897eb4c5e781247bc48dfd96a71a0c90",
    ["compute_delta", "update_dialogue_state"],
)
(convert,) = functions(
    "FnCTOD/src/sgd/schema2function.py",
    "b321de5f34367e502b055b6880eeef46e692b5ecb5f77f454d0a24310896d401",
    ["schema2function"],
)
schemas = json.loads(
    pinned(
        "schema.json",
        "0b4af32e01695aec4788681fe6b22fb7ee908907269f5ac7167d01f4c4132bcb",
    )
)
shards = [
    (
        "dialogues_010.json",
        "b4fc2c16d0cb46e14d0def357f4a941ee61fad3c6c8dd430ac8bae6145f1e4d0",
    ),
    (
        "dialogues_011.json",
        "1c2e312ce653bdd4ba1fe74b44ef20b36bab74b8ccf7bc2e591c632d5492a21b",
    ),
]


class Identity:
    """Keep multiword gold values as a single symbol, bypassing neural decoding."""

    def tokenize(self, value):
        return [value]

    def convert_ids_to_tokens(self, values):
        return values


def replay(prev, current, slots, counts):
    counts["pairs"] += 1
    ops, values, _ = label(slots, prev, current.copy(), Identity())
    counts.update(ops)
    _, state = post(slots, ops, prev.copy(), values, Identity(), "4")
    counts["som_exact"] += int(state == current)
    counts["ref_exact"] += int(update(prev, delta(prev, current)) == current)


schema_counts = Counter()
services = {}
for schema in schemas:
    desc = convert(schema)
    params = desc["parameters"]
    services[schema["service_name"]] = list(params["properties"])
    schema_counts["services"] += 1
    schema_counts["modeled_slots"] += len(params["properties"])
    for spec in params["properties"].values():
        schema_counts["nonstandard_type"] += int(
            spec["type"] not in {"boolean", "integer", "string"}
        )
        schema_counts["type_enum_mismatch"] += int(
            bool(spec.get("enum"))
            and spec["type"] in {"boolean", "integer"}
            and all(isinstance(v, str) for v in spec["enum"])
        )
    schema_counts["services_with_other_requirements"] += int(
        any(
            set(i["required_slots"]) != set(params["required"])
            for i in schema["intents"]
        )
    )
sgd = Counter()
for path, sha in shards:
    for dialogue in json.loads(pinned(path, sha)):
        sgd["dialogues"] += 1
        prev = {}
        for turn in dialogue["turns"]:
            if turn["speaker"] != "USER":
                continue
            for frame in turn["frames"]:
                domain = frame["service"]
                slots = frame["state"]["slot_values"]
                current = {k: v[0] for k, v in slots.items()}
                sgd["multiple_values"] += sum(len(v) > 1 for v in slots.values())
                replay(prev.get(domain, {}), current, services[domain], sgd)
                prev[domain] = current
synthetic = Counter()
keys = ["project-format", "project-color"]
states = [
    {k: v for k, v in zip(keys, values) if v}
    for values in itertools.product([None, "light blue", "red", "dontcare"], repeat=2)
]
for prev, current in itertools.product(states, repeat=2):
    replay(prev, current, keys, synthetic)
sentinels = {}
for value in ["[DELETE]", "[EOS]", "none", "a ##b", "a : b"]:
    prev = {keys[0]: "old"}
    curr = {keys[0]: value}
    ops, vals, _ = label(keys, prev, curr.copy(), Identity())
    sentinels[value] = {
        "som": post(keys, ops, prev.copy(), vals, Identity(), "4")[1],
        "ref": update(prev, delta(prev, curr)),
    }
print(
    json.dumps(
        {
            "schema": schema_counts,
            "sgd": sgd,
            "synthetic": synthetic,
            "literal_edge_cases": sentinels,
        },
        sort_keys=True,
        indent=2,
    )
)
