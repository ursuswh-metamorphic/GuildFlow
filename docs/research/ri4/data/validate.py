"""Verify RI4 v1 from any directory. No label output or model calls."""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "ri3/implementations"))
from tracker import step, valid


def padded(row, n):
    """Insert observations before the last turn, keeping all target IDs intact."""
    ts = row["turns"]
    if n not in (8, 16, 32, 64) or len(ts) >= n:
        raise ValueError("expected an original short dialogue and a supported length")
    pad = []
    for i in range(n - len(ts)):
        phrase = ["Office temperature", "Nhiá»‡t Ä‘á»™ vÄƒn phÃ²ng"]
        k = {"en": 0, "vi": 1, "mix": i % 2}[row["lang"]]
        pad.append(
            {
                "speaker": ts[i % len(ts)]["speaker"],
                "text": f"{phrase[k]} ({i + 1}): {21 + i % 5} Â°C.",
                "op": "NOOP",
                "target": "",
                "items": [],
            }
        )
    return {**row, "turns": ts[:-1] + pad + ts[-1:]}


def replay(row):
    state = {}
    for i, t in enumerate(row["turns"]):
        x = {k: t[k] for k in ("speaker", "text")}
        e = {k: t[k] for k in ("op", "target", "items")}
        if not valid(state, x, i, e):
            raise ValueError("invalid trajectory")
        state = step(state, x, i, e)
    return state


def check(public=False):
    files = json.loads((ROOT / "freeze.json").read_bytes())["sha256"]
    for name, expected in files.items():
        if public and name == "test.jsonl":
            continue
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError("hash mismatch " + name)
    seen = set()
    for split in ("dev", "val", "test"):
        if public and split == "test":
            continue
        rows, inputs = [
            list(map(json.loads, (p / (split + ".jsonl")).read_bytes().splitlines()))
            for p in (ROOT, ROOT / "inputs")
        ]
        assert len(rows) == 6
        assert sorted(r["lang"] for r in rows) == ["en", "en", "mix", "mix", "vi", "vi"]
        for row, plain in zip(rows, inputs, strict=True):
            ts = row["turns"]
            assert 5 <= len(ts) <= 7
            assert plain == {
                "id": row["id"],
                "turns": [{"speaker": t["speaker"], "text": t["text"]} for t in ts],
            }
            keys = (
                {row["id"], row["pair"], tuple(t["op"] for t in ts)}
                | {t["speaker"] for t in ts}
                | {t["text"].casefold() for t in ts}
            )
            assert not keys & seen
            seen.update(keys)
            result = replay(row)
            for n in (8, 16, 32, 64):
                assert result == replay(padded(row, n))
        print(split, len(rows), sum(len(r["turns"]) for r in rows), "verified")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("requires assertions")
    check(public=sys.argv[1:] == ["--public"])
