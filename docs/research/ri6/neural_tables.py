"""Read aligned predictions. No model access."""

import json
from pathlib import Path


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


def table():
    primary = read("neural_scores")
    secondary = read("neural_refined")["variants"]
    lines = [
        "# Matched CPU neural experiments",
        "",
        "All rows are development diagnostics. The first six learned decoders share one MiniLM pass. Rows below the separator are exploratory retraining after overlap review. [Protocol](NEURAL_PROTOCOL.md) · [plans](neural_plans.json) · [primary traces](neural_scores.json) · [secondary traces](neural_refined.json).",
        "",
        "Active P/R/F1 counts exact action tuples excluding passive types. All F1 adds passive types. Op is macro F1 on operations. Ref and edit require ordered target IDs and full exact UPDATE turns respectively. Wrong is unrelated changes / opportunities. Unsafe counts mutations on passive turns. Coverage counts nonempty decoded outputs including passive acts. Holds include CLARIFY. JGA counts all matching snapshots through each horizon.",
        "",
    ]
    for split in ("long", "fresh"):
        lines.extend(
            [
                f"## {split}",
                "",
                "|Arm|P|R|Active F1|All F1|Op|Ref|Edit|Wrong|Unsafe|Holds|Coverage|JGA16|32|64|128|",
                "|---|" + "---:|" * 15,
            ]
        )
        for name, d in list(primary.items()) + [
            (k, v["scores"]) for k, v in secondary.items()
        ]:
            r = d[split]["pooled"]
            if name == "original_joint":
                lines.append("|**Retrained**|" + " |" * 15)
            a = r["active"]
            cells = [
                name,
                a["precision"],
                a["recall"],
                a["f1"],
                r["all"]["f1"],
                r["macro"],
                r["references"],
                r["edit"],
                r["unrelated"],
                r["unsafe"],
                r["holds"],
                r["coverage"],
                *[r["prefix"].get(str(n), "—") for n in (16, 32, 64, 128)],
            ]
            lines.append(
                "|"
                + "|".join(
                    f"{v:.3f}"
                    if isinstance(v, float)
                    else "/".join(map(str, v))
                    if isinstance(v, list)
                    else str(v)
                    for v in cells
                )
                + "|"
            )
        lines += [""]
    lines += [
        "## Boundaries",
        "",
        "Long reuses three 128-turn scenarios. Mixed was partly completed by the lead. The [48-turn diagnostic](nb_notes.md) was frozen before import, with 16 turns per language. It is agent-authored. Language and scenario are confounded. No independent test labels, population intervals or semantic requirement F1. Full per-language and class metrics and confidence bins are archived. Gold states enter scoring only. No graph, alias or lexical intent classifier runs in these arms.",
        "",
        "The structural span enumerator exposes all single capital letters and ISO dates, including ambiguous pronoun I. A model chooses an operation, pointer and value, then fixed patch checks run. Invalid output is held. A label encoding limitation can become a training error. Historical benchmark CPU results remain [controls](31_LONG_TABLES.md), never candidates. B6 obtained .327 active F1 on long vs .162 joint neural. Neither qualifies.",
        "",
        "One long message at Vietnamese turn 111 exactly matches a dev message. Initial results include this overlap. Retrained results remove it from the bank (383 rows), then add 54 consumed first-transfer examples (437 rows). No evaluation labels enter training. No threshold was optimized on a reserved test. All results remain exploratory.",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    Path("MATCHED_BENCHMARK_RESULTS.md").write_bytes(table().encode())
