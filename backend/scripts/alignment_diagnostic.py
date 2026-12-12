"""One synthetic post-fix observation, preserving the rejected comparison run."""

import argparse
import json
import subprocess
from pathlib import Path

from app.core.config import Settings
from app.intelligence.alignment import assess_alignment
from app.intelligence.provider import PROMPT_VERSION, StructuredProvider


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner-authorized-free-synthetic", action="store_true")
    args = parser.parse_args()
    if not args.owner_authorized_free_synthetic:
        parser.error("Continuing owner Free-only synthetic authorization required")
    root = Path(__file__).parents[2]
    target = root / "docs/ai/runs/alignment-version-followup.json"
    if target.exists():
        raise RuntimeError("FOLLOWUP_ALREADY_RESERVED_NO_AUTOMATIC_RETRY")
    prior = json.loads((root / "docs/ai/runs/product-comparison.json").read_text())
    failed = next(r for r in prior["runs"] if r["name"] == "C2_version_aware")
    assert failed["errorCode"] == "FOREIGN_ALIGNMENT_EVIDENCE"
    config = Path.home() / "AppData/Local/GuildFlow/ai/groq.env"
    settings = Settings(_env_file=config)
    assert settings.ai_endpoint == "https://api.groq.com/openai/v1"
    assert settings.ai_model == "openai/gpt-oss-120b"
    settings = settings.model_copy(
        update={
            "ai_enabled": True,
            "ai_request_interval_seconds": 65,
            "ai_max_request_bytes": 24576,
            "ai_estimated_request_token_budget": 7200,
        }
    )
    source = subprocess.check_output(
        ["git", "-c", f"safe.directory={root.as_posix()}", "-C", str(root), "rev-parse", "HEAD"],
        text=True,
    ).strip()
    report = {
        "kind": "ACTUAL_SYNTHETIC_VERSION_ALIGNMENT_FOLLOWUP",
        "sourceCommit": source,
        "promptVersion": PROMPT_VERSION,
        "model": settings.ai_model,
        "priorRun": "product-comparison.json:C2_version_aware",
        "maximumRequests": 1,
        "paidSpendingAuthorizedUSD": 0,
        "input": failed["input"],
        "result": None,
        "status": "NOT_SENT",
        "humanLabelStatus": "AGENT_DRAFTED_NOT_HUMAN_VALIDATED",
        "financialAuthority": False,
        "publicBroadcasts": 0,
    }
    provider = StructuredProvider(settings, capture_outputs=True, max_requests=1)

    def reserve():
        with target.open("x") as stream:
            json.dump({**report, "status": "RESERVED"}, stream, indent=2)

    provider.before_request = reserve
    try:
        report["result"] = assess_alignment(failed["input"]["context"], provider).model_dump()
        report["status"] = "OUTPUT_VALIDATED"
    except Exception as exc:
        report["status"] = "FAILED"
        code = str(exc)
        report["errorCode"] = code if code.isupper() and len(code) < 80 else type(exc).__name__
    report["trace"], report["stageOutputs"] = provider.trace, provider.captured_outputs
    target.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "requests": provider.trace["requests"]}))


if __name__ == "__main__":
    main()
