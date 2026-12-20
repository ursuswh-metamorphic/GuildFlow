"""Render measured counts from the original and post-hoc archives."""

import json
from pathlib import Path


def table():
    lines = [
        "# E3 measurement appendix",
        "",
        "Each fraction is a count. Passive columns report incorrect changes, edit and target columns report matches. Multiple tags can describe one message. Proposals count turns with any proposed action on the passive slice before reduction. Holds include CLARIFY across all turns. Wrong sibling counts are relative to predicted rows. Reset means the preceding gold rows replace active records only, never the prediction indexes. See [methods](30_LONG_RESULTS.md).",
        "",
    ]
    data = {
        **json.loads(Path("long.json").read_bytes()),
        **json.loads(Path("alias_scores.json").read_bytes()),
    }
    for group in ["all", "en_vi", "mix", "en", "vi"]:
        lines.extend(
            [
                f"## {group}",
                "",
                "|Arm|Description|Conditional|Hypothetical|Dated|Passive|Proposals|Edits|Indirect edits|Targets|Wrong siblings|Holds|Action F1|JGA16|32|64|128|",
                "|---|" + "---:|" * 16,
            ]
        )
        for arm, result in data.items():
            r = result["scores"][group]
            cells = [arm.replace("_", " ")]
            for k in ("description", "conditional", "hypothetical", "dated", "any"):
                cells.append(f"{r[k]['unsafe']}/{r[k]['n']}")
            cells.append(str(r["any"]["proposed"]))
            cells.extend(
                "/".join(map(str, r[k]))
                for k in ["updates", "indirect_edits", "references", "unrelated"]
            )
            cells.extend([str(r["holds"]), f"{r['active']['f1']:.3f}"])
            cells.extend(f"{v:.3f}" for v in r["prefix"].values())
            lines.append("|" + "|".join(cells) + "|")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    Path("31_LONG_TABLES.md").write_bytes(table().encode())
