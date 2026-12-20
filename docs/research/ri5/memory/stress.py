import json
from pathlib import Path

from probe import predict, prefix


def version_gate(rows, q):
    target = predict(rows, 8, "hybrid", q)
    return (
        target
        if any(
            key == target and tick <= 8 and set(q.split()) <= set(text.split())
            for key, _, text, tick, _ in rows
        )
        else None
    )


def main():
    rows = prefix(8)
    out = []
    for query, gold in [
        ("amber badge", None),
        ("red archive", None),
        ("red folder", "a"),
        ("amber please", "e"),
    ]:
        out.append(
            [
                query,
                gold,
                predict(rows, 8, "event", query),
                predict(rows, 8, "hybrid", query),
                version_gate(rows, query),
            ]
        )
    print(out)
    Path(__file__).with_suffix(".json").write_text(
        json.dumps(out, indent=1) + "\n", encoding="utf8", newline="\n"
    )


if __name__ == "__main__":
    main()
