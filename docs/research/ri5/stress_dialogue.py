"""Falsify eligibility checks under synthetic gold history. No provider."""

import json
from pathlib import Path

from dialogue import LANGS, apply
from score_dialogue import canonical, gold_after


def stress():
    records = []
    states = {k: {} for k in LANGS}
    for r in map(json.loads, Path("data/dev.jsonl").read_bytes().splitlines()):
        if r["turn"] > 32:
            continue
        state = states[r["lang"]]
        msg = [r["turn"], r["speaker"], r["text"]]
        e = r["events"][0]
        mutation = None
        if e["op"] == "UPDATE" and e["dependency"]:
            mutation = canonical(e)
            mutation[-1] = ""
        if r["challenge"] == "quote":
            targets = [k for k, v in state.items() if v["object"] in r["text"]]
            if targets:
                mutation = ["CONFIRM", targets[0]]
        if mutation:
            after, ok = apply(state, msg, [mutation])
            records.append(
                {
                    "lang": r["lang"],
                    "turn": r["turn"],
                    "mutation": mutation,
                    "accepted": ok,
                    "changed": after != state,
                }
            )
        states[r["lang"]] = gold_after(state, r)
    return records


if __name__ == "__main__":
    out = stress()
    print(
        [
            (r["lang"], r["turn"], r["mutation"][0], r["accepted"], r["changed"])
            for r in out
        ]
    )
    Path("dialogue_stress.json").write_bytes(
        (json.dumps(out, ensure_ascii=False, indent=1) + "\n").encode()
    )
