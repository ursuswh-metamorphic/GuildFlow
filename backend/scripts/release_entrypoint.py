"""Only for isolated local release demo; never loads owner keys or configuration."""

import json
import os
import sys
from pathlib import Path


def main():
    if os.environ.get("GUILDFLOW_RELEASE_DEMO") != "true":
        raise SystemExit("Explicit local release demo required")
    if os.environ.get("GUILDFLOW_CHAIN_ID") != "31337":
        raise SystemExit("Release demo refuses any public chain")
    deployment = json.loads(Path("/release/deployment.json").read_text())
    if deployment["chainId"] != 31337 or deployment["kind"] != "LOCAL_ANVIL_ONLY":
        raise SystemExit("Invalid isolated demo deployment")
    for field, key in [
        ("REGISTRY_ADDRESS", "registry"),
        ("REGISTRY_CODE_HASH", "registryCodeHash"),
        ("EVIDENCE_ADDRESS", "evidence"),
        ("EVIDENCE_CODE_HASH", "evidenceCodeHash"),
        ("ESCROW_ADDRESS", "escrow"),
        ("ESCROW_CODE_HASH", "escrowCodeHash"),
        ("TOKEN_ADDRESS", "token"),
    ]:
        os.environ["GUILDFLOW_" + field] = deployment[key]
    os.environ["GUILDFLOW_EVIDENCE_ENCRYPTION_KEY"] = Path("/release/evidence.key").read_text()
    action = sys.argv[1]
    commands = {
        "api": [
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "0.0.0.0",
            "--port",
            "8000",
            "--no-access-log",
        ],
        "worker": ["-m", "app.worker"],
        "seed": ["-m", "scripts.initialize_release_demo"],
    }
    os.execv(sys.executable, [sys.executable, *commands[action]])


if __name__ == "__main__":
    main()
