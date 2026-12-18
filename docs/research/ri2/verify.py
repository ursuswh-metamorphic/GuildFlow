"""Verify the supplied pilot without modifying it. Use an empty scratch path."""

import hashlib
import json
import os
import platform
import runpy
import shutil
import subprocess
import sys
import time
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify(scratch):
    source = ROOT / "pilot"
    hashes = json.loads((ROOT / "pilot-hashes.json").read_bytes())
    if (
        scratch.is_relative_to(source)
        or source.is_symlink()
        or set(hashes) != {x.name for x in source.iterdir()}
    ):
        raise ValueError("Unexpected pilot layout")
    scratch.mkdir()
    for name, expected_hash in hashes.items():
        p = source / name
        if p.is_symlink() or not p.is_file() or digest(p) != expected_hash:
            raise ValueError(name)
        shutil.copyfile(p, scratch / name)
        if digest(scratch / name) != expected_hash:
            raise ValueError(name)
    report = {
        "python": platform.python_version(),
        "archive_files": {p.name: digest(p) for p in source.iterdir() if p.is_file()},
    }
    for name in ("fetch_inputs", "run_pilot", "run_predicates"):
        t = time.perf_counter()
        subprocess.run(
            [sys.executable, "-I", "-X", "utf8", str(scratch / (name + ".py"))],
            check=True,
            env=dict(os.environ, OPENBLAS_NUM_THREADS="1"),
        )
        report[name] = round(time.perf_counter() - t, 4)
        if name == "fetch_inputs" and (
            digest(scratch / "refpydst_dialogue_state.py")
            != "0592aacb06e2f6d5462f076f5aa6a49a897eb4c5e781247bc48dfd96a71a0c90"
        ):
            raise ValueError("Unexpected upstream source")
    for name in ("results.json", "predicate_results.json"):
        old, new = [json.loads((d / name).read_bytes()) for d in (source, scratch)]
        extras = sorted(new.keys() - old.keys())
        if not all(k in new and new[k] == v for k, v in old.items()) or extras not in (
            [],
            ["error_examples"],
        ):
            raise ValueError("Metric drift: " + name)
        report[name] = {
            "equal": old == new,
            "provided_fields_equal": True,
            "extra_fields": extras,
            "rerun": {k: new[k] for k in old},
        }
    update = runpy.run_path(str(scratch / "run_pilot.py"))["update"]
    state = {"a": "1", "b": "2"}
    tests = [
        ({"a": "3"}, {"a": "3", "b": "2"}),
        ({"c": "4"}, {**state, "c": "4"}),
        ({"a": "[DELETE]"}, {"b": "2"}),
        ({"c": "[DELETE]"}, state),
        ({}, state),
        ({"a": "1"}, state),
    ]
    for delta, expected in tests:
        if update(state, delta) != expected or state != {"a": "1", "b": "2"}:
            raise ValueError("Control failed")
    report["local_controls"] = len(tests)
    report["environment"] = {
        k: version(k)
        for k in ["scikit-learn", "numpy", "scipy", "threadpoolctl", "joblib"]
    }
    path = ROOT / "pilot-replay.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print({k: report[k]["equal"] for k in ("results.json", "predicate_results.json")})


if __name__ == "__main__":
    verify(Path(sys.argv[1]).resolve())
