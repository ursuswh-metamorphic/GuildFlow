"""Additional reporting only. Use aggregate results without reading withheld labels."""

from analysis import row
from score import dump, ev, read


def display(r):
    m = r["metrics"]
    c = r["counts"]
    a = r["extra"]

    def frac(v, n, d):
        return f"{v.get(n, 0)}/{v.get(d, 0)}" if v.get(d) else "—"

    return [
        r["arm"],
        m["precision"],
        m["recall"],
        m["f1"],
        m["delta"],
        m["jga"],
        frac(c, "condition", "conditional"),
        frac(c, "correction", "edits"),
        frac(c, "target", "refs"),
        frac(c, "reference_cross", "cross"),
        frac(c, "abstain", "ambiguous"),
        frac(c, "negative", "neg"),
        frac(a, "logical", "logicalN"),
        frac(a, "preserved", "preserveN"),
        frac(a, "recovered", "broken"),
        frac(c, "false_change", "idle"),
    ]


def table(cols, records):
    return [row(cols), row(["---"] * len(cols))] + [row(v) for v in records]


def main():
    reg = read("results/registry.json")
    text = [
        "# By component and language",
        "",
        "Unrelated preservation counts entries that were right before a turn and should not change. Recovery means an exact state following any inexact one. Logical type is positional within an event with matching operation. Neither logic nor speaker is an independent entailment judgment. A missing denominator appears as a dash. Metrics are exact and provisional.",
        "",
    ]
    for part in ("dev", "val", "test"):
        if part not in reg:
            continue
        points = read(f"results/{part}.json")
        text += ["## " + part, ""] + table(
            [
                "Arm",
                "P",
                "R",
                "Item F1",
                "Delta",
                "JGA",
                "Cond",
                "Edit",
                "Target",
                "Cross-speaker",
                "Clarify",
                "Neg",
                "Logic",
                "Preserve",
                "Repair",
                "Idle errors",
            ],
            [display(r) for r in points],
        )
        text += ["", "### Language, two projects each", ""] + table(
            [
                "Arm",
                "Language",
                "F1",
                "Delta",
                "JGA",
                "Correction",
                "Target",
                "Condition",
            ],
            [
                [r["arm"], lang]
                + [
                    v[k]
                    for k in ("f1", "delta", "jga", "correction", "target", "condition")
                ]
                for r in points
                for lang, v in r["languages"].items()
            ],
        )
        text += [
            "",
            "### Exact edit fields requiring matching operation and target",
            "",
        ] + table(
            [
                "Arm",
                "Edits",
                "Verb",
                "Object",
                "Condition",
                "Modality",
                "Logic",
                "Polarity",
            ],
            [
                [r["arm"], r["counts"]["edits"]]
                + [
                    r["extra"].get(k, 0)
                    for k in (
                        "action",
                        "object",
                        "condition",
                        "modality",
                        "logic",
                        "polarity",
                    )
                ]
                for r in points
            ],
        )
        text += [
            "",
            "### Alternate AND carry sensitivity, excluded from selection",
            "",
        ] + table(
            ["Arm", "F1", "Delta", "JGA", "Correction"],
            [
                [name]
                + [
                    r["policy"]["carry_and"][k]
                    for k in ("f1", "delta", "jga", "correction")
                ]
                for name, r in reg[part].items()
            ],
        )
        text += [
            "",
            "### Changes to top-two history under each arm's predicted prefix",
            "",
        ] + table(
            ["Arm", "Vs lexical", "Vs no latest", "Live targets", "References"],
            [
                [name]
                + [
                    r["retrieval"].get(k, 0)
                    for k in ("changed_vs_flat", "changed_vs_origin", "present", "refs")
                ]
                for name, r in reg[part].items()
            ],
        )
        text += [""]
        b = next(r for r in points if r["arm"] == "B1")
        names = {
            "dev": ["R1", "H1", "B0"],
            "val": ["R1", "H1", "B0"],
            "test": [r["arm"] for r in points if r != b],
        }[part]
        dump(
            f"results/{part}-vs-B1.json",
            {
                r["arm"]: ev.paired(r["groups"], b["groups"])
                for r in points
                if r["arm"] in names
            },
        )
    from pathlib import Path

    Path("results/diagnostics.md").write_bytes(
        ("\n".join(text).strip() + "\n").encode()
    )


if __name__ == "__main__":
    main()
