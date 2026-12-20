"""Only synthetic fixed prompts. No file, tool or web inputs."""

import json
import logging
import os
import re
import sqlite3
import sys
import time
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from google import genai
from google.genai import types

from harness import execute, key

logging.disable(logging.CRITICAL)


def client():
    return genai.Client(
        api_key=os.environ["GEMINI_API_KEY"],
        vertexai=False,
        http_options=types.HttpOptions(
            base_url="https://generativelanguage.googleapis.com",
            retry_options=types.HttpRetryOptions(attempts=1),
            timeout=30000,
        ),
    )


def discover(c):
    return {
        m.name: (m.input_token_limit, m.output_token_limit, m.supported_actions)
        for m in c.models.list()
        if m.name and re.fullmatch(r"models/gemini[-.a-zA-Z0-9]+", m.name)
    }


class Gemini:
    def __init__(self, c):
        self.c = c

    def generate(self, spec):
        cfg = types.GenerateContentConfig(
            max_output_tokens=spec["max"],
            thinking_config=types.ThinkingConfig(thinking_level=spec["thinking"])
            if "thinking" in spec
            else None,
            response_mime_type="application/json",
            response_json_schema=spec["schema"],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=True
            ),
        )
        res = self.c.models.generate_content(
            model=spec["model"], contents=spec["prompt"], config=cfg
        )
        use = res.usage_metadata
        return res.text or "", {
            "actual": res.model_version,
            "finish": str(res.candidates[0].finish_reason)
            if res.candidates
            else "blocked",
            "input": use.prompt_token_count,
            "output": use.candidates_token_count,
            "thinking": use.thoughts_token_count,
            "total": use.total_token_count,
        }


def check_policy(policy, models):
    model = policy["model"]
    if (
        model != "gemini-helium"
        or policy["tier"] != "FREE"
        or policy["verified"] is not True
        or "models/" + model not in models
        or "generateContent" not in models["models/" + model][2]
        or policy["date"] != datetime.now(UTC).date().isoformat()
        or policy["local_rpm"] != 1
        or policy["local_size_guard"] != 2304
        or not 1 <= policy["limit"] <= min(4, policy["local_dispatch_cap"])
    ):
        raise ValueError()
    return model


def run(action):
    print("google-genai", genai.__version__)
    with client() as c:
        models = discover(c)
        if action == "list":
            Path("private").mkdir(exist_ok=True)
            Path("private/discovery.json").write_text(json.dumps(models, indent=1))
            print(sorted(models))
            return
        policy = json.loads(Path("private/free.json").read_bytes())
        model = check_policy(policy, models)
        if action not in ("smoke", "pilot") or (
            action == "smoke" and policy["limit"] != 1
        ):
            raise ValueError()
        cases = json.loads(Path("pilot.json").read_bytes())[:1] + json.loads(
            Path("batches.json").read_bytes()
        )
        if action == "pilot":
            smoke = key(dict(cases[0], model=model, sdk=genai.__version__))
            with closing(
                sqlite3.connect("file:private/runs.sqlite?mode=ro", uri=True)
            ) as db:
                row = db.execute(
                    "SELECT raw FROM calls WHERE k=? AND status='ok'", (smoke,)
                ).fetchone()
                if not row or json.loads(row[0]) != {"ops": ["ADD"]}:
                    raise ValueError()
        for i, case in enumerate(cases[: policy["limit"]]):
            if i:
                time.sleep(65)
            check_policy(policy, models)
            if (
                case["max"] + len(json.dumps(case, ensure_ascii=False).encode())
                > policy["local_size_guard"]
            ):
                raise ValueError()
            spec = dict(case, model=model, sdk=genai.__version__)
            _, usage = execute(
                Gemini(c), "private/runs.sqlite", spec, policy["limit"], pause=65
            )
            print(key(spec)[:10], usage)


if __name__ == "__main__":
    try:
        run(sys.argv[1])
    except Exception as e:  # noqa: BLE001 - redact upstream details
        print(type(e).__name__, getattr(e, "code", None))
        sys.exit(1)
