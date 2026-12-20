"""Run from extraction, with the pinned source files staged as in RI2."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ri2" / "semantic"))
import components

if __name__ == "__main__":
    Path("upstream.json").write_text(
        json.dumps(components.components(), indent=2) + "\n",
        encoding="utf8",
        newline="\n",
    )
