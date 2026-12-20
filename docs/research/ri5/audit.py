import hashlib
import json
import subprocess
from pathlib import Path

base = "739716daffe835dcd3368dc7c6cfd2a7276ad87b"
root = Path(__file__).resolve().parents[3]
rows = {}
for folder in [
    "ai",
    "research/requirement-intelligence",
    "research/ri2",
    "research/ri3",
    "research/ri4",
]:
    for name in (
        subprocess.check_output(
            [
                "git",
                "-c",
                "safe.directory=" + root.as_posix(),
                "-C",
                str(root),
                "ls-tree",
                "-r",
                "--name-only",
                base,
                "docs/" + folder,
            ]
        )
        .decode()
        .splitlines()
    ):
        raw = (root / name).read_bytes().replace(b"\r\n", b"\n")
        lines = raw.decode("utf-8-sig", errors="replace").splitlines()
        rows[name] = [
            len(lines),
            hashlib.sha256(raw).hexdigest(),
            next((s for s in lines if s.startswith("# ")), "")[:100]
            if name.endswith(".md")
            else "",
        ]
print(len(rows), sum(r[0] for r in rows.values()))
Path("inventory.json").write_text(
    json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n"
)
