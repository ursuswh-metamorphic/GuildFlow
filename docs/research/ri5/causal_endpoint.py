"""Consume one missing recovery step, never repeat an evaluated message."""

import json
import sqlite3
import sys
import time
from contextlib import closing
from pathlib import Path

from jsonschema import Draft202012Validator

from causal import DB, build, initial, scripts, transition
from harness import execute, key

EXTRA = "private/causal-endpoint-v1.sqlite"


def resume(rows):
    if (
        [r[1] for r in rows] != ["transient", "ok", "ok", "ok"]
        or rows[0][0] != rows[1][0]
        or rows[0][2] is not None
    ):
        raise ValueError("expected one failed start and three complete responses")
    cases = scripts()
    live = list(map(initial, cases))
    for t, (digest, _, raw, usage, start) in enumerate(rows[1:]):
        jobs, spec = build(cases, live, t)
        if (
            key(spec) != digest
            or usage["actual"] != spec["model"]
            or usage["finish"] != "FinishReason.STOP"
        ):
            raise ValueError("replay")
        parsed = json.loads(raw)
        Draft202012Validator(spec["schema"]).validate(parsed)
        for (i, _, p), proposal in zip(jobs, parsed["rows"], strict=True):
            live[i] = transition(p, proposal)[0]
    return build(cases, live, 3)[1]


def run():
    from gemini import Gemini, check_policy, client, discover, genai

    with closing(sqlite3.connect(f"file:{DB}?mode=ro", uri=True)) as conn:
        rows = [
            (k, s, r, json.loads(u), a)
            for k, s, r, u, a in conn.execute(
                "select k,status,raw,usage,start from calls order by rowid"
            )
        ]
    spec = resume(rows)
    if spec["sdk"] != genai.__version__:
        raise ValueError("version")
    time.sleep(max(0, 66 + rows[-1][-1] - time.time()))
    with client() as c:
        policy = json.loads(Path("private/free.json").read_bytes())
        if check_policy(policy, discover(c)) != spec["model"]:
            raise ValueError("model")
        _, usage = execute(Gemini(c), EXTRA, spec, 1, pause=65)
        print(usage)


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:  # noqa: BLE001 - no credential details
        print(type(exc).__name__)
        sys.exit(1)
