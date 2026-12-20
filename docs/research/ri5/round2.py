import json
import re
from pathlib import Path

from operations import cue, cues, read, score


def classify(text, mode):
    if mode == 0:
        return cue(text)
    text = text.lower()
    if mode >= 2:
        text = re.sub(r"\bkhông đồng ý\b", "phản đối", text)
    if mode == 3:
        text = re.sub(r'"[^"]*"|“[^”]*”', "", text)
        if (
            re.search(r"\bdo not add\b.*\bkeep as is\b", text)
            or not text.strip()
            or re.search(r"\bevidence\b", text)
        ):
            return []
    return [
        k
        for k, v in cues.items()
        if re.search(r"(?<!\w)(?:" + v + r")(?!\w)", text)
        or (k == "CLARIFY" and "?" in text)
    ] or ["ADD"]


def run():
    rows = read("dev")
    g = [sorted(set(r["ops"])) for r in rows]
    result = {}
    for i in range(4):
        p = [classify(r["text"], i) for r in rows]
        metrics = score(g, p)
        result[i] = {"metrics": metrics, "covered": sum(map(bool, p)), "predictions": p}
        print(i, metrics["exact"], metrics["f"], result[i]["covered"])
    Path("round2.json").write_bytes((json.dumps(result) + "\n").encode())


if __name__ == "__main__":
    run()
