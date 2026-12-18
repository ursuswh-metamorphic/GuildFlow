import base64
import hashlib
import json
import sys
from pathlib import Path

part = sys.argv[1]
arms = sys.argv[2:]


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


if (
    part not in ("dev", "val", "test")
    or not arms
    or len(arms) != len(set(arms))
    or any(
        a
        not in ["B1", "B0", "B2", "B3", "C0", "C2", "R1", "H1", "H2", "H3", "H4", "H5"]
        for a in arms
    )
):
    raise ValueError
if part != "dev":
    lock = json.loads(Path(part + "-lock.json").read_bytes())
    if not set(arms) <= set(lock["arms"]) or any(
        digest(p) != v for p, v in lock["hashes"].items()
    ):
        raise ValueError("lock")
if any(Path(f"runs/{part}-{a}.json").exists() for a in arms):
    raise FileExistsError
p = Path(f"data/inputs/{part}.jsonl")
if (
    digest(p)
    != json.loads(Path("data/freeze.json").read_bytes())["sha256"][
        f"inputs/{part}.jsonl"
    ]
):
    raise ValueError
rows = [{"turns": json.loads(x)["turns"]} for x in p.read_bytes().splitlines()]
if len(rows) != 6 or any(
    set(t) != {"speaker", "text"} or not all(type(v) == str for v in t.values())
    for d in rows
    for t in d["turns"]
):
    raise ValueError
print("import os,base64,importlib;from pathlib import Path;os.chdir('/content/ri3')")
for f, b in [
    ("engine.py", Path("engine.py").read_bytes()),
    (part + ".json", json.dumps(rows).encode()),
]:
    print(f"Path('{f}').write_bytes(base64.b64decode({base64.b64encode(b)!r}))")
print("import engine;importlib.reload(engine);print('ready')")
