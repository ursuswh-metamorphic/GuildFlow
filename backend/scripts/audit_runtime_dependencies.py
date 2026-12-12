"""Read-only OSV batch audit of frozen public PyPI runtime dependencies."""

import json
import re
import subprocess
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

import httpx


def main():
    root = Path(__file__).parents[2]
    exported = subprocess.check_output(
        [
            "uv",
            "export",
            "--frozen",
            "--no-dev",
            "--format",
            "requirements-txt",
            "--no-hashes",
        ],
        cwd=root / "backend",
        text=True,
    )
    pins = sorted(
        {
            match.groups()
            for line in exported.splitlines()
            if (match := re.match(r"^([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+-]+)", line))
        }
    )
    assert pins
    queries = [
        {"package": {"name": name, "ecosystem": "PyPI"}, "version": version}
        for name, version in pins
    ]
    response = httpx.post(
        "https://api.osv.dev/v1/querybatch",
        json={"queries": queries},
        timeout=30,
        follow_redirects=False,
    )
    response.raise_for_status()
    rows = response.json()["results"]
    assert len(rows) == len(pins)
    assert all("error" not in row and not row.get("next_page_token") for row in rows)
    dependencies = [
        {"name": name, "version": version, "vulns": row.get("vulns", [])}
        for (name, version), row in zip(pins, rows, strict=True)
    ]
    count = sum(len(d["vulns"]) for d in dependencies)
    report = {
        "kind": "ACTUAL_OSV_FROZEN_RUNTIME_QUERY",
        "checkedAt": datetime.now(UTC).isoformat(),
        "source": "https://api.osv.dev/v1/querybatch",
        "packageCount": len(dependencies),
        "lockHash": sha256((root / "backend/uv.lock").read_bytes()).hexdigest(),
        "dependencies": dependencies,
        "vulnerabilityRecords": count,
        "limitations": [
            "Known advisory matching is not proof of security",
            "Environment markers retained in export; all pinned branches queried",
        ],
    }
    (root / "docs/testing/product-python-advisory.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(json.dumps({"packages": len(dependencies), "vulnerabilityRecords": count}))
    if count:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
