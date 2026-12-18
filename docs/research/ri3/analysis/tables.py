"""Deterministically render benchmark and runtime tables from sealed files."""

import json
from pathlib import Path


def read(name):
    return json.loads(Path(name).read_bytes())


def render(name, text):
    Path(name + ".md").write_bytes((text.strip() + "\n").encode())


def table(cols, rows):
    def row(r):
        return "| " + " | ".join("—" if v is None else str(v) for v in r) + " |"

    return "\n".join([row(cols), row(["---"] * len(cols))] + [row(r) for r in rows])


reg = read("results/registry.json")
runs = reg["runs"]
metrics = [
    "f1",
    "delta",
    "jga",
    "condition",
    "negative",
    "target",
    "valid",
    "op",
    "abstain",
]
diagnostics = read("results/diagnostics.json")
for part in ["dev", "val", "test"]:
    keys = sorted(k for k, r in runs.items() if r["part"] == part)
    if not keys:
        continue
    gpu = [k for k in keys if runs[k]["gpu"]]
    body = [
        f"# {part} · frozen prediction readout",
        "All rates are proportions. Missing denominators are shown as dashes. Rows marked A0 and A2 are historical adapters. Empty and oracle are controls. See [metrics](../08_EVALUATION_PROTOCOL.md).",
        table(
            ["Method"] + metrics,
            [
                [runs[k]["mode"]] + [runs[k]["metrics"][m] for m in metrics]
                for k in keys
            ],
        ),
    ]
    body.append("## Operation and content diagnostics")
    body.append(
        table(
            [
                "Method",
                "Raw op hits",
                "Decode failures",
                "Schema/reference rejects",
                "Lexical rejects",
                "Accepted",
                "Item TP",
                "FP",
                "FN",
                "JGA exact",
                "N",
            ],
            [
                [runs[k]["mode"]]
                + [
                    diagnostics[k]["counts"].get(m, 0)
                    for m in [
                        "raw_op_hits",
                        "decode",
                        "schema_or_reference",
                        "lexical",
                        "accepted",
                    ]
                ]
                + [
                    read(runs[k]["result"])["selective"]["counts"].get(m, 0)
                    for m in ["match", "unsupported", "miss", "jga", "n"]
                ]
                for k in gpu
            ],
        )
    )
    body.append("## Fixed proposal ablations")
    body.append(
        table(
            [
                "Mode",
                "Turn only evidence F1",
                "Field F1",
                "Turn only JGA",
                "Field JGA",
                "Reset JGA",
                "Changed JGA",
                "First 3",
                "6th and later",
                "Wrong idle change rate",
            ],
            [
                [runs[k]["mode"]]
                + [
                    read(runs[k]["result"])[arm]["metrics"][m]
                    for arm, m in [
                        ("span", "f1"),
                        ("selective", "f1"),
                        ("span", "jga"),
                        ("selective", "jga"),
                        ("reset", "jga"),
                        ("selective", "changed"),
                        ("selective", "first"),
                        ("selective", "late"),
                        ("selective", "false_change"),
                    ]
                ]
                for k in gpu
            ],
        )
    )
    body.append("## Language diagnostics")
    body.append(
        table(
            ["Method", "Language", "F1", "Delta", "JGA", "Condition", "Target"],
            [
                [runs[k]["mode"], lang]
                + [obs[m] for m in ["f1", "delta", "jga", "condition", "target"]]
                for k in gpu
                for lang, obs in read(runs[k]["result"])["selective"][
                    "languages"
                ].items()
            ],
        )
    )
    body.append("## Compute")
    body.append(
        table(
            [
                "Method",
                "Requests¹",
                "Tokens in",
                "Tokens out",
                "Seconds",
                "s/discussion",
                "Peak GiB",
                "Mean score",
            ],
            [
                [
                    runs[k]["mode"],
                    runs[k]["calls"],
                    runs[k]["tokensIn"],
                    runs[k]["tokensOut"],
                    round(runs[k]["seconds"], 2),
                    round(
                        runs[k]["seconds"] / len(read(runs[k]["prediction"])["rows"]), 2
                    ),
                    round(runs[k]["peak_bytes"] / 2**30, 3),
                    runs[k]["merit"],
                ]
                for k in gpu
            ],
        )
    )
    body.append(
        "¹ One example per stage, GPU tensor batches shared. Generation time excludes setup. Selection mean is (exact item F1 + exact delta F1 + JGA)/3. Speed versus mean score frontier on this split: "
        + ", ".join(reg["pareto"][part])
        + "."
    )
    render("results/" + part, "\n\n".join(body))
