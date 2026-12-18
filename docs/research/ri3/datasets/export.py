"""Export sealed inputs for independent routing. No reference keys or future labels."""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
if __name__ == "__main__":
    folder = BASE / "inputs"
    folder.mkdir(exist_ok=True)
    for part in ("dev", "val", "test"):
        path = BASE / (part + ".jsonl")
        if not path.exists():
            continue
        with (folder / path.name).open("w", encoding="utf-8", newline="\n") as out:
            for line in path.read_bytes().splitlines():
                row = json.loads(line)
                messages = [
                    {"speaker": t["speaker"], "text": t["text"]} for t in row["turns"]
                ]
                print(
                    json.dumps(
                        {"id": row["id"], "turns": messages}, ensure_ascii=False
                    ),
                    file=out,
                )
