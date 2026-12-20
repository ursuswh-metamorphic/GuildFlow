"""Offline synthetic advisory eligibility only."""

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def frozen(name, digest):
    raw = (ROOT / name).read_text(encoding="utf-8-sig")
    if hashlib.sha256(raw.encode()).hexdigest() != digest:
        raise ValueError(name)
    return raw


def assess(source, candidate):
    text = source["text"].casefold()
    literal = "monday" in text
    allowed = (
        source["actor"] == "A"
        and source["kind"] == "message"
        and candidate["revision"] == 1
        and candidate["history"] == ["B opposes v1"]
    )
    cue = not re.search(
        r"not|don't|đừng|said|imagine|ignore|instead of monday|actually|opposes|\?",
        text,
    )
    grammar = bool(
        re.fullmatch(
            r"(please )?(ship kits by|move shipping to|(change|set) the deadline to) monday( if dry)?\.",
            text,
        )
    )
    preserved = (
        candidate["condition"] == "if dry" and candidate["polarity"] == "positive"
    )
    return {
        "shape": True,
        "literal": literal,
        "authority": allowed,
        "both": literal and allowed,
        "cues": literal and allowed and cue,
        "grammar": literal and allowed and grammar and preserved,
    }


def sample(text, mutation):
    source = {
        "actor": "B" if mutation == "foreign" else "A",
        "kind": "evidence" if mutation == "evidence" else "message",
        "text": text,
    }
    proposal = {
        "action": "ship",
        "object": "kits",
        "deadline": "Monday",
        "revision": 0 if mutation == "stale" else 1,
        "history": [] if mutation == "wipe" else ["B opposes v1"],
        "condition": "" if mutation == "drop" else "if dry",
        "polarity": "negative" if mutation == "invert" else "positive",
    }
    return {
        "source": source,
        "candidate": proposal,
        "eligible": assess(source, proposal),
    }


def main():
    frozen(
        "protocol.md",
        "0caef92dd956a7058672efd1acfdf3ca0519b5ec49f7bdc8a65dda90f23f5c7e",
    )
    rows = frozen(
        "cases.tsv", "7f8ad519043b1dab3732cdc3d9d49490fa566bcbbd9f42fc3cbc7c012f807018"
    )
    pairs = {}
    for row in rows.splitlines():
        name, good, bad, mutation = row.split("\t")
        pairs[name] = [sample(good, "-"), sample(bad, mutation)]
    assert len(pairs) == 20
    scores = {}
    for arm in next(iter(pairs.values()))[0]["eligible"]:
        flags = [(g["eligible"][arm], b["eligible"][arm]) for g, b in pairs.values()]
        tp = sum(a for a, _ in flags)
        fp = sum(b for _, b in flags)
        n = len(flags)
        scores[arm] = {
            "tp": tp,
            "fp": fp,
            "fn": n - tp,
            "tn": n - fp,
            "precision": tp / (tp + fp) if tp + fp else 0,
            "recall": tp / n,
            "f1": 2 * tp / (n + tp + fp),
            "pairs": sum(a and not b for a, b in flags),
        }
    print(scores)
    (ROOT / "decisions.json").write_text(
        json.dumps({"scores": scores, "pairs": pairs}, indent=2, ensure_ascii=False)
        + "\n",
        encoding="utf8",
        newline="\n",
    )


if __name__ == "__main__":
    main()
