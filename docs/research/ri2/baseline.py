"""Recheck the archived AD6 runs without calling either RI-1 writer."""

import json
import sys
from pathlib import Path

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parents[2] / "backend"))
from scripts.ri.baseline import compare
from scripts.ri.discourse import run
from scripts.ri.inventory import inventory

if __name__ == "__main__":
    runs = base.parent / "requirement-intelligence" / "runs"
    v = compare("validation", {"AD6": inventory})["AD6"]["metrics"]
    d = run()["AD6"]
    for filename, actual, keys in [
        ("validation-methods", {"metrics": v}, ["metrics"]),
        ("discourse", d, ["counts", "f1", "cases"]),
    ]:
        expected = json.loads((runs / (filename + ".json")).read_bytes())["AD6"]
        for k in keys:
            if json.loads(json.dumps(actual[k])) != expected[k]:
                raise ValueError(filename + " drift " + k)
    (base / "baseline.json").write_bytes(
        (
            json.dumps(
                {"validation": v, "discourse": d["counts"], "discourseF1": d["f1"]},
                indent=2,
            )
            + "\n"
        ).encode()
    )
