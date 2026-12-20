"""Replay both generations. Freeze e1.json separately."""

import json
from hashlib import sha256
from pathlib import Path

import challenge
import unseen
from e1 import Semantic, Tracker, evaluate, report
from grounded import Grounded


def experiment():
    digest = sha256(Path("unseen.py").read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest not in Path("27_SECOND_TRANSFER_PROTOCOL.md").read_text(encoding="utf8"):
        raise ValueError("changed transfer data")
    return {
        name: {
            "scores": evaluate(factory, unseen.streams()),
            "pairs": challenge.probe(("B6",), factory),
        }
        for name, factory in (("baseline", Tracker), ("E1", Semantic), ("E2", Grounded))
    }


if __name__ == "__main__":
    data = experiment()
    report(data)
    Path("e2.json").write_bytes(
        (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    )
