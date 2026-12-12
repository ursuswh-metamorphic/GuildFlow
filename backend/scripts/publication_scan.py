"""Read-only current/reachable-history scan; report metadata, never matching bytes."""

import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).parents[2]
GIT = ["git", "-c", "safe.directory=" + ROOT.as_posix()]
PATTERNS = {
    "private-key-header": re.compile(
        rb"-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----"
    ),
    "groq-key-prefix": re.compile(rb"gsk_[A-Za-z0-9_-]{32,}"),
    "github-token-prefix": re.compile(rb"gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,}"),
    "encrypted-keystore-ciphertext": re.compile(rb'"ciphertext"\s*:\s*"[a-fA-F0-9]{64,}"'),
}
SECRET_NAMES = {
    "GUILDFLOW_AI_API_KEY",
    "GUILDFLOW_GITHUB_CLIENT_SECRET",
    "GUILDFLOW_GITHUB_WEBHOOK_SECRET",
    "GUILDFLOW_GITHUB_APP_PRIVATE_KEY",
    "GUILDFLOW_EVIDENCE_ENCRYPTION_KEY",
    "GUILDFLOW_SMTP_PASSWORD",
}


def git(*args):
    return subprocess.check_output([*GIT, *args], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="final-publication-scan.json")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9-]+\.json", args.output):
        parser.error("Expected a report basename")
    known = []
    compared_names = set()
    private_files = [
        *ROOT.glob(".env*"),
        Path(os.environ["LOCALAPPDATA"]) / "GuildFlow/ai/groq.env",
        Path(os.environ["LOCALAPPDATA"]) / "GuildFlow/secrets/github.env",
    ]
    for path in private_files:
        if path.name.endswith("example") or not path.is_file():
            continue
        for name, value in dotenv_values(path, interpolate=False).items():
            if name in SECRET_NAMES and value and len(value.strip()) >= 12:
                compared_names.add(name)
                known.append(value.strip().encode())
                known.append(json.dumps(value.strip())[1:-1].encode())
    known = sorted(set(known))
    matches, scanned = [], {"currentFiles": 0, "reachableBlobs": 0, "reachableBlobBytes": 0}

    def inspect(data, origin, locator, object_id=None):
        rules = [name for name, pattern in PATTERNS.items() if pattern.search(data)]
        if any(secret in data for secret in known):
            rules.append("exact-known-private-configuration-value")
        if rules:
            matches.append(
                {
                    "origin": origin,
                    "path": locator,
                    "object": object_id,
                    "rules": rules,
                    "contentFingerprint": hashlib.sha256(data).hexdigest(),
                    "classification": "REQUIRES_REVIEW_NO_MATCHING_CONTENT_DISCLOSED",
                }
            )

    paths = git("ls-files", "--cached", "--others", "--exclude-standard", "-z").split(b"\0")
    for raw in sorted(set(paths)):
        if not raw:
            continue
        path = ROOT / raw.decode("utf-8")
        if path.is_file():
            scanned["currentFiles"] += 1
            inspect(path.read_bytes(), "CURRENT_TRACKED_OR_UNIGNORED", raw.decode("utf-8"))
    objects = git("rev-list", "--objects", "--all").decode("utf-8").splitlines()
    with subprocess.Popen(
        [*GIT, "cat-file", "--batch"], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as process:
        for entry in objects:
            identity, _, path = entry.partition(" ")
            process.stdin.write((identity + "\n").encode())
            process.stdin.flush()
            header = process.stdout.readline().decode().split()
            size = int(header[2])
            data = process.stdout.read(size)
            assert process.stdout.read(1) == b"\n"
            if header[1] == "blob":
                scanned["reachableBlobs"] += 1
                scanned["reachableBlobBytes"] += size
                inspect(data, "REACHABLE_GIT_HISTORY", path, identity)
        process.stdin.close()
        assert process.wait() == 0
    report = {
        "kind": "READ_ONLY_PUBLICATION_CANDIDATE_SCAN",
        "revision": git("rev-parse", "HEAD").decode().strip(),
        "scope": "Current tracked/unignored files plus blobs reachable from all local refs",
        "scanned": scanned,
        "knownSecretRepresentationsCompared": len(known),
        "configuredSecretNamesCompared": sorted(compared_names),
        "candidates": matches,
        "secretValuesPrinted": False,
        "historyRewritten": False,
        "limits": [
            "Patterns cannot prove all secrets absent",
            "Binary images require visual inspection",
            "Private data and licenses need separate owner/editorial review",
            "Unreachable Git objects not scanned",
        ],
    }
    (ROOT / "docs/testing" / args.output).write_text(json.dumps(report, indent=2) + "\n")
    print(
        json.dumps(
            {"scanned": scanned, "candidateRecords": len(matches), "secretValuesPrinted": False}
        )
    )


if __name__ == "__main__":
    main()
