"""Restore only the already-authorized webhook receiver; no login/admin exposure."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

import httpx
from dotenv import dotenv_values

from app.core.config import Settings
from app.integrations.github import GithubClient

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--origin", help="Reuse the public origin of the already-started local tunnel"
    )
    options = parser.parse_args()
    if options.origin and not re.fullmatch(
        r"https://[a-z0-9-]+\.trycloudflare\.com", options.origin
    ):
        raise RuntimeError("EXPECTED_VERIFIED_RECEIVER")
    local = Path(os.environ["LOCALAPPDATA"])
    executable = local / "GuildFlow/tools/cloudflared/2026.11.2/cloudflared-windows-amd64.exe"
    expected = "555b46c85582461d189cac30d14ad05480d612613801be9f110b8ce08c5b2113"
    if hashlib.sha256(executable.read_bytes()).hexdigest() != expected:
        raise RuntimeError("TUNNEL_BINARY_CHANGED")
    suffix = uuid4().hex[:10]
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    origin = "http://127.0.0.1:28080"
    with httpx.Client(timeout=10, follow_redirects=False) as client:
        try:
            existing = client.get(origin)
            ready = existing.status_code == 200 and existing.text.startswith("GuildFlow synthetic")
        except httpx.HTTPError:
            ready = False
        else:
            if not ready:
                raise RuntimeError("LOCAL_GATEWAY_IDENTITY_MISMATCH")
        if not ready:
            with (local / f"Temp/guildflow-gateway-{suffix}.log").open("wb") as log:
                gateway = subprocess.Popen(
                    [sys.executable, "-m", "scripts.webhook_gateway", "--port", "28080"],
                    cwd=ROOT / "backend",
                    stdin=subprocess.DEVNULL,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    creationflags=flags,
                )
            for _ in range(10):
                if gateway.poll() is not None:
                    raise RuntimeError("LOCAL_GATEWAY_STOPPED")
                try:
                    response = client.get(origin)
                    if response.status_code == 200 and response.text.startswith(
                        "GuildFlow synthetic"
                    ):
                        ready = True
                        break
                except httpx.HTTPError:
                    pass
                time.sleep(1)
            if not ready:
                gateway.terminate()
                raise RuntimeError("LOCAL_GATEWAY_NOT_VERIFIED")
        log_path = local / f"Temp/guildflow-tunnel-{suffix}.log"
        tunnel = None
        public = options.origin
        if public is not None:
            probe = subprocess.run(
                ["node", str(ROOT / "docs/testing/check-webhook-origin.cjs"), public],
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            if probe.returncode != 0:
                raise RuntimeError("HTTPS_RECEIVER_ISOLATION_NOT_VERIFIED")
            checks = json.loads(probe.stdout)["checks"]
        else:
            public, checks, tunnel = start_public_tunnel(executable, origin, log_path, flags)
    values = dotenv_values(local / "GuildFlow/secrets/github.env", interpolate=False)
    github = GithubClient(
        Settings(**{k.removeprefix("GUILDFLOW_").lower(): v for k, v in values.items()})
    )
    try:
        callback = public + "/api/v1/webhooks/github"
        configured, _ = github.request(
            "PATCH", "/app/hook/config", github.app_token(), {"url": callback}
        )
        if configured.get("url") != callback:
            raise RuntimeError("HOOK_CONFIGURATION_NOT_VERIFIED")
    finally:
        github.close()
    report = {
        "kind": "VERIFIED_RESTORED_WEBHOOK",
        "origin": public,
        "gatewayPort": 28080,
        "checks": checks,
        "tunnelPid": tunnel.pid if tunnel else None,
        "appHookURL": callback,
    }
    (ROOT / "docs/testing/webhook-current.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


def start_public_tunnel(executable, origin, log_path, flags):
    with log_path.open("xb") as log:
        tunnel = subprocess.Popen(
            [
                str(executable),
                "tunnel",
                "--url",
                origin,
                "--no-autoupdate",
                "--protocol",
                "http2",
                "--metrics",
                "127.0.0.1:0",
            ],
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            creationflags=flags,
        )
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        if tunnel.poll() is not None:
            raise RuntimeError("TUNNEL_STOPPED")
        match = re.search(
            r"https://[a-z0-9-]+\.trycloudflare\.com", log_path.read_text(errors="replace")
        )
        if match:
            try:
                probe = subprocess.run(
                    ["node", str(ROOT / "docs/testing/check-webhook-origin.cjs"), match.group()],
                    capture_output=True,
                    text=True,
                    check=False,
                    timeout=min(45, max(1, deadline - time.monotonic())),
                )
                if probe.returncode == 0:
                    return match.group(), json.loads(probe.stdout)["checks"], tunnel
            except subprocess.TimeoutExpired:
                pass
        time.sleep(2)
    tunnel.terminate()
    raise RuntimeError("PUBLIC_RECEIVER_NOT_VERIFIED")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("STOPPED_SAFELY: " + type(error).__name__)
        raise SystemExit(1) from None
