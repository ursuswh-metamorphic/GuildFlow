"""Build a concise index over archived measurements without re-running timing."""

import json
from pathlib import Path


def load(name):
    return json.loads(Path(name + ".json").read_bytes())


def table():
    results = load("scores")
    lines = [
        "# Observed causal results",
        "",
        "Each row covers 384 turns. Atomic P/R/F1 counts exact event triples including passive acts, not semantic clause annotations. Operations are multiset macro F1 over the class union. Ref and edit count exact turns. Wrong counts changes to unrelated items. Hold includes explicit clarification. Times are single local sums in ms. Bytes count only serialized retrieval responses. See [details](scores.json) for every class, language and endpoint and [decisions](traces.jsonl). R times and predictions are in [comparison](comparison.json).",
        "",
    ]
    for split in ("dev", "validation"):
        lines += [
            f"## {split}",
            "",
            "|Arm|P|R|F1|Op|Ref|Edit|JGA 16|32|64|128|Drop|Wrong|Hold|ms|Bytes|",
            "|---|" + "---:|" * 15,
        ]
        group = {m: r[split]["pooled"] for m, r in results.items()}
        group["R"] = load("comparison")["scores"][split]
        for m, r in group.items():
            a = r["atomic"]
            nums = [
                a["precision"],
                a["recall"],
                a["f1"],
                r["macro"],
                r["ref"],
                r["edit"],
                *[x["jga"] for x in r["horizons"].values()],
                r["drop"],
                r["unrelated"],
                r["abstain"],
                r["ms"],
                r["bytes"],
            ]
            lines.append(
                "|"
                + m
                + "|"
                + "|".join(
                    f"{x:.3f}"
                    if isinstance(x, float)
                    else "/".join(map(str, x))
                    if isinstance(x, list)
                    else str(x)
                    for x in nums
                )
                + "|"
            )
        lines += [
            "",
            "### B6 by language",
            "",
            "|Language|Atomic F1|Macro|JGA 128|Errors by operation (missed / extra)|",
            "|---|---:|---:|---:|---|",
        ]
        for lang, r in results["B6"][split]["languages"].items():
            errors = ", ".join(
                f"{k} {v['gold'] - v['hit']}/{v['pred'] - v['hit']}"
                for k, v in r["classes"].items()
                if v["f1"] < 1
            )
            lines.append(
                f"|{lang}|{r['atomic']['f1']:.3f}|{r['macro']:.3f}|{r['horizons']['128']['jga']:.3f}|{errors or 'none'}|"
            )
        lines += [""]
    return "\n".join(lines)


if __name__ == "__main__":
    Path("13_EXPERIMENT_RESULTS.md").write_bytes(table().encode())
