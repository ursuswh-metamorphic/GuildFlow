"""Create isolated blank English/Vietnamese annotation packets. No gold or predictions."""

import hashlib
import json
import sys
from pathlib import Path

base = Path(__file__).resolve().parents[1]
root = Path(sys.argv[1])
root.mkdir(exist_ok=False)
data = [
    json.loads(line)["turns"]
    for line in (base / "datasets/inputs/test.jsonl").read_bytes().splitlines()
]
for role in ("annotator-A", "annotator-B", "adjudicator"):
    folder = root / role
    folder.mkdir()
    with (folder / "blank.jsonl").open("x", encoding="utf8", newline="\n") as out:
        for i, d in sorted(
            enumerate(data),
            key=lambda p: hashlib.sha256(f"{role}-{p[0]}".encode()).digest(),
        ):
            for j, t in enumerate(d):
                print(
                    json.dumps(
                        {
                            "case": i,
                            "index": j,
                            **t,
                            "op": None,
                            "target": None,
                            "atoms": [],
                            "evidence": [],
                            "reason": None,
                            "ambiguities": [],
                            "confidence": None,
                        },
                        ensure_ascii=False,
                    ),
                    file=out,
                )
    (folder / "instructions.md").write_bytes(
        (base / "analysis/ANNOTATION.md").read_bytes()
    )
