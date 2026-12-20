"""Helium Free only. No gold labels in the request path."""

import hashlib
import json
import time
from copy import deepcopy
from pathlib import Path

from harness import execute

DB = "private/helium4096.sqlite"


def specs():
    data = Path("batches.json").read_bytes().replace(b"\r\n", b"\n")
    if (
        hashlib.sha256(data).hexdigest()
        != "93f97e861994c7f6453fd05e65a47015ccf779eb36526fd580ae907b1a6a1937"
    ):
        raise ValueError("inputs changed")
    base = json.loads(data)[2]
    base.update(max=4096, model="gemini-helium", sdk="3.12.0")
    header, body = base["prompt"].split("\n")
    cases = json.loads(body)
    arms = [base, dict(base, thinking="MINIMAL")]
    for start in [0, 5]:
        half = deepcopy(base)
        half["prompt"] = (
            header
            + "\n"
            + json.dumps(
                cases[start : start + 5], ensure_ascii=False, separators=(",", ":")
            )
        )
        half["schema"]["properties"]["answers"].update(minItems=5, maxItems=5)
        arms.append(half)
    return arms


def run():
    from gemini import Gemini, check_policy, client, discover, genai

    policy = json.loads(Path("private/free.json").read_bytes())
    cases = specs()
    if genai.__version__ != "3.12.0" or policy["limit"] != 4:
        raise ValueError("configuration")
    with client() as c:
        models = discover(c)
        for i, spec in enumerate(cases):
            if i:
                time.sleep(65)
            if check_policy(policy, models) != spec["model"]:
                raise ValueError("model")
            _, usage = execute(Gemini(c), DB, spec, 4, pause=65)
            print(i, usage, flush=True)
            if (
                usage["actual"] != spec["model"]
                or usage["finish"] != "FinishReason.STOP"
            ):
                raise ValueError("unexpected response")


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:  # noqa: BLE001 - sanitize SDK failures
        print(type(exc).__name__)
        raise SystemExit(1) from None
