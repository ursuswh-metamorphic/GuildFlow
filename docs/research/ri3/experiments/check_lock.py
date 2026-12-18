"""Fail closed before exporting a test split. Does not read test content into the prompt."""

import json
import sys
from pathlib import Path

from evaluate import sha


def check(requested):
    cfg = json.loads(Path("configs/lock.json").read_bytes())
    allowed = {cfg["chosen"], cfg["comparison"]}
    if (
        len(allowed) != 2
        or not requested
        or set(requested) - allowed
        or len(set(requested)) != len(requested)
    ):
        raise ValueError("Only frozen distinct arms allowed")
    for k, h in cfg["sources"].items():
        if sha(k) != h:
            raise ValueError(f"Changed {k}")
    for mode, _, digest in cfg["validation"]:
        if sha(f"predictions/val-{mode}.json") != digest:
            raise ValueError("Changed validation predictions")
    for mode in requested:
        if Path(f"predictions/test-{mode}.json").exists():
            raise FileExistsError(mode)


if __name__ == "__main__":
    check(sys.argv[1:])
