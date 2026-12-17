"""L2. Post-hoc diagnostic on public span offsets and authored controls only."""

import json
import re
from pathlib import Path

from app.intelligence.graph import digest
from scripts.research_v4 import FROZEN, fixtures

LIVE = Path(__file__).resolve().parents[2] / "docs/research/runs/free-v1.json"
CONTROLS = (
    ("bundle", "Book tables and chairs.", "Web booking only.", False),
    ("name", "Display research and development.", "Display research and development.", False),
    ("compound", "Log in and out.", "Log in and out.", True),
    ("ellipsis", "Upload videos and captions.", "Upload videos. Excluded: upload captions.", True),
    ("pair", "Read and write notes.", "Read notes. Write notes.", True),
    ("qualifier", "Pay if signed and verified.", "Pay if signed. Pay if verified.", False),
    ("sequence", "Save files; email files.", "Save files. Do not email files.", True),
)


def flags(text, signed):
    parts = re.split(r"\s+and\s+|;\s*", text.casefold().strip(" ."))
    clauses = [s.strip() for s in signed.casefold().split(".") if s.strip()]
    matches = [{i for i, s in enumerate(clauses) if f" {part} " in f" {s} "} for part in parts]
    # A second, distinct clause is a reason to inspect, never proof of independence.
    return dict(
        conjunction=len(parts) > 1,
        separateClauses=len(matches) > 1 and all(matches) and not set.intersection(*matches),
    )


def check():
    report = json.loads(LIVE.read_bytes())
    if report["dataset"] != FROZEN or report["stoppedOnFailure"]:
        raise ValueError("Unmatched report")
    data = {
        case: (signed, req) for group, case, signed, req, _ in fixtures()["scope"] if group == "dev"
    }
    rows = []
    for arm in report["results"]:
        if arm["arm"] != "atomic":
            continue
        signed, req = data[arm["case"]]
        for item in arm["decisions"]["items"]:
            start, end = item["requestSpan"]
            rows.append(dict(case=arm["case"], span=[start, end], **flags(req[start:end], signed)))
    controls = [
        dict(case=name, expected=label, **flags(req, signed))
        for name, req, signed, label in CONTROLS
    ]
    return dict(
        inputHash=digest(report),
        controlsHash=digest(CONTROLS),
        observed=rows,
        probes=controls,
        externalRequests=0,
        changesOutput=False,
    )


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
