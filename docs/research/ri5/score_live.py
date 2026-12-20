"""Read journal without making network requests. Keep unreviewed outputs private."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path

from harness import key


def normalize(values):
    return [s.strip().casefold() for s in values]


def evaluate(raw, expected, index):
    if raw is None:
        return 0
    answer = json.loads(raw)
    predictions = [answer["ops"]] if index == 0 else answer["answers"]
    return sum(
        normalize(p) == normalize(g) for p, g in zip(predictions, expected, strict=True)
    )


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


def main():
    cases = read("pilot")[:1] + read("batches")
    labels = [read("pilot_key")[:1]] + read("batch_key")
    report = []
    with closing(sqlite3.connect("file:private/runs.sqlite?mode=ro", uri=True)) as db:
        for i, (spec, gold) in enumerate(zip(cases, labels, strict=True)):
            digest = key(dict(spec, model="gemini-helium", sdk="3.12.0"))
            attempts = db.execute(
                "SELECT status,ms,raw,usage FROM calls WHERE k=? ORDER BY rowid",
                (digest,),
            ).fetchall()
            for status, ms, raw, usage in attempts:
                exact = evaluate(raw, gold, i) if status == "ok" else 0
                print(i, status, ms, exact, len(gold), usage)
                report.append(
                    [i, digest, status, ms, raw, json.loads(usage), exact, len(gold)]
                )
    Path("private/observations.json").write_bytes(
        (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode()
    )


if __name__ == "__main__":
    main()
