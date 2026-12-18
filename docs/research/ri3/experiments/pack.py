"""Build a code-only kernel setup or an input-only split transfer on stdout."""

import base64
import hashlib
import json
import sys
from pathlib import Path

part = sys.argv[1]
assets = [
    "configs/model.json",
    "prompts/instructions.txt",
    "prompts/examples.json",
    "implementations/model.py",
    "implementations/tracker.py",
]
if part == "setup":
    print(
        "from pathlib import Path\nimport base64,sys,os\nPath('/content/ri3').mkdir(exist_ok=True)\nos.chdir('/content/ri3')"
    )
elif part == "compact":
    print("os.chdir('/content/ri3')")
    assets = ["implementations/compact.py", "prompts/compact.txt", "prompts/demos.json"]
else:
    if part not in ("dev", "val", "test"):
        raise ValueError
    assets = [f"datasets/inputs/{part}.jsonl"]
    print("os.chdir('/content/ri3')")
for name in assets:
    b = Path(name).read_bytes()
    if part not in ("setup", "compact"):
        if (
            hashlib.sha256(b).hexdigest()
            != json.loads(Path("datasets/freeze.json").read_bytes())["sha256"][
                f"inputs/{part}.jsonl"
            ]
        ):
            raise ValueError
        for line in b.splitlines():
            if any(set(t) != {"speaker", "text"} for t in json.loads(line)["turns"]):
                raise ValueError
        b = b"\n".join(
            json.dumps(
                {"id": str(i), "turns": json.loads(line)["turns"]}, ensure_ascii=False
            ).encode()
            for i, line in enumerate(b.splitlines())
        )
    dest = (
        name.split("/", 1)[1]
        if name.startswith(("datasets/", "implementations/"))
        else name
    )
    print(
        f"p=Path({dest!r})\np.parent.mkdir(exist_ok=True)\np.write_bytes(base64.b64decode({base64.b64encode(b)!r}))"
    )
if part == "setup":
    print("sys.path.insert(0,os.getcwd())\nimport model\nmodel.setup()")
elif part == "compact":
    print("import importlib, compact; importlib.reload(compact)")
else:
    print("print('inputs ready')")
