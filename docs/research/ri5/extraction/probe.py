"""E5.1 deterministic component diagnostic."""

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent
VERB = r"\b(seal|weigh|release|sort|archive|đếm|cân|gửi|lưu|mở|scan)\b"


def parse(speaker, text, stage):
    text = text.lower().strip('"')
    if stage == 3 and ('"' in text or text.endswith(" it")):
        return []
    parts = re.split(r" (and|or|và|hoặc) ", text) if stage else [text]
    link = (
        "single" if len(parts) == 1 else ("and" if parts[1] in {"and", "và"} else "or")
    )
    frames = []
    for part in parts[::2]:
        m = re.search(VERB, part)
        if not m:
            continue
        sign = (
            "-" if re.search(r"\b(not|never|đừng|không)\b", part[: m.start()]) else "+"
        )
        tail = part[m.end() :].strip()
        split = re.split(r" (?=after |before |khi |nếu )", tail, maxsplit=1)
        frames.append(
            [
                speaker,
                m.group(),
                split[0],
                split[1] if len(split) > 1 else "",
                sign,
                link,
            ]
        )
    if stage >= 2:
        for i in range(len(frames) - 2, -1, -1):
            if not frames[i][2]:
                frames[i][2] = frames[i + 1][2]
    return [row for row in frames if row[2]]


def score(rows, mode):
    def project(atoms):
        return Counter(
            tuple(a[1:3] if mode == "pair" else a)
            for a in atoms
            if mode != "qual" or a[3]
        )

    hits = pred = gold = 0
    for r in rows:
        p, g = map(project, (r["pred"], r["gold"]))
        hits += (p & g).total()
        pred += p.total()
        gold += g.total()
    return {
        "hit": hits,
        "pred": pred,
        "gold": gold,
        "precision": hits / max(1, pred),
        "recall": hits / max(1, gold),
        "f1": 2 * hits / max(1, pred + gold),
    }


def main():
    output = {}
    for i, name in enumerate(["single", "split", "inherit", "eligible"]):
        rows = []
        for k, line in enumerate(
            (ROOT / "cases.txt").read_text(encoding="utf-8-sig").splitlines(), 1
        ):
            lang, speaker, text, g = line.split("|")
            pred = parse(speaker, text, i)
            gold = [a.split("/") for a in g.split(";") if a]
            rows.append(
                {
                    "id": k,
                    "lang": lang,
                    "pred": pred,
                    "gold": gold,
                    "exact": sorted(pred) == sorted(gold),
                }
            )
        result = {mode: score(rows, mode) for mode in ["pair", "tuple", "qual"]}
        result["exact"] = sum(r["exact"] for r in rows)
        print(
            name,
            result["exact"],
            *[result[t]["f1"] for t in ["pair", "tuple"]],
            result["qual"]["recall"],
            [r["id"] for r in rows if not r["exact"]],
        )
        output[name] = {"rows": rows, "scores": result}
    (ROOT / "results.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\n",
        encoding="utf8",
        newline="\n",
    )


if __name__ == "__main__":
    main()
