"""Recompute the frozen microprobe from screened responses, without SDK or credentials."""

import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator

from harness import key
from score_live import normalize, read


def replay(rows):
    cases = read("pilot")[:1] + read("batches")
    labels = [read("pilot_key")[:1]] + read("batch_key")
    totals = Counter()
    scores = []
    for index, (row, case, gold) in enumerate(zip(rows, cases, labels, strict=True)):
        i, digest, status, ms, raw, usage, recorded, n = row
        if i != index or digest != key(dict(case, model="gemini-helium", sdk="3.12.0")):
            raise ValueError("unexpected request or order")
        if usage["actual"] != "gemini-helium":
            raise ValueError("unexpected model")
        if (
            status == "invalid_or_unavailable"
            and usage["finish"] == "FinishReason.MAX_TOKENS"
        ):
            if usage["thinking"] + usage["output"] != case["max"]:
                raise ValueError("cap mismatch")
            try:
                json.loads(raw)
            except json.JSONDecodeError:
                hits = [False] * len(gold)
            else:
                raise ValueError("unexpected complete JSON")
        elif status == "ok" and usage["finish"] == "FinishReason.STOP":
            answer = json.loads(raw)
            Draft202012Validator(case["schema"]).validate(answer)
            predicted = [answer["ops"]] if index == 0 else answer["answers"]
            hits = [
                normalize(a) == normalize(b)
                for a, b in zip(predicted, gold, strict=True)
            ]
        else:
            raise ValueError("unexpected finish")
        if recorded != sum(hits) or n != len(hits):
            raise ValueError("score mismatch")
        scores.append(hits)
        totals.update(
            {k: usage[k] or 0 for k in ("input", "output", "thinking", "total")}
        )
        totals["latency_ms"] += ms
    return {"scores": scores, "totals": dict(totals)}


if __name__ == "__main__":
    print(json.dumps(replay(json.loads(Path("helium.json").read_bytes())), indent=1))
