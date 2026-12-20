"""Hash staged/tracked RI5 text files as found on disk. Use after git add."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "registry.json"


def included(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing or symlinked entry")
    relative = path.relative_to(ROOT)
    if path == OUTPUT or any(p.startswith(".") for p in relative.parts):
        return False
    if set(relative.parts) & {"__pycache__", "private", "cache", "node_modules"}:
        return False
    if path.suffix.lower() in {
        ".pem",
        ".dpapi",
        ".key",
        ".pfx",
        ".sqlite",
        ".db",
        ".pyc",
    } or path.name.lower() in {"credentials.json", "secrets.json", "test.jsonl"}:
        raise ValueError("Unexpected private or generated file in index")
    return True


def digest():
    names = (
        subprocess.check_output(
            [
                "git",
                "-c",
                "safe.directory=" + ROOT.parents[2].as_posix(),
                "ls-files",
                "-z",
                "--",
                ".",
            ],
            cwd=ROOT,
        )
        .decode("utf8")
        .split("\0")
    )
    rows = {}
    for name in sorted(filter(None, names)):
        path = ROOT / name
        if included(path):
            raw = path.read_bytes().replace(b"\r\n", b"\n")
            rows[name] = hashlib.sha256(raw).hexdigest()
    if "registry.py" not in rows:
        raise ValueError("Stage RI5 research files before hashing")
    return (
        json.dumps({"algorithm": "SHA256-LF", "files": rows}, indent=2, sort_keys=True)
        + "\n"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    text = digest()
    if args.write:
        OUTPUT.write_text(text, encoding="utf8", newline="\n")
    elif OUTPUT.read_text(encoding="utf8") != text:
        raise SystemExit("Registry mismatch")
    print("Registered", len(json.loads(text)["files"]), "files")
