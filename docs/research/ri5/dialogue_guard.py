"""Post-hoc offline checks. Never part of the recorded Helium prompts."""

import json
import re
from pathlib import Path

from dialogue import LANGS, apply
from score_dialogue import canonical, gold_after
from stress_dialogue import stress


def mentions(label, text):
    return bool(re.search(r"(?<!\w)" + re.escape(label) + r"(?!\w)", text))


def screened(state, msg, events):
    _, ok = apply(state, msg, events)
    if not ok:
        return False
    visible = re.sub(r'“[^”]*”|"[^"]*"', "", msg[2])
    for e in events:
        if e[0] in ("CONFIRM", "REJECT", "REVOKE", "UPDATE") and not mentions(
            state[e[1]]["object"], visible
        ):
            return False
        if e[0] == "UPDATE":
            candidates = [k for k, v in state.items() if mentions(v["object"], e[2])]
            if candidates != ([e[3]] if e[3] else []):
                return False
    return True


def run():
    states = {k: {} for k in LANGS}
    faults = {(r["lang"], r["turn"]): r["mutation"] for r in stress()}
    lost = []
    accepted = []
    for r in map(json.loads, Path("data/dev.jsonl").read_bytes().splitlines()):
        if r["turn"] > 32:
            continue
        k = r["lang"]
        pair = (k, r["turn"])
        msg = [r["turn"], r["speaker"], r["text"]]
        if not screened(states[k], msg, [canonical(e) for e in r["events"]]):
            lost.append(pair)
        if pair in faults and screened(states[k], msg, [faults[pair]]):
            accepted.append(pair)
        states[k] = gold_after(states[k], r)
    print("rejected controls", lost, "accepted mutations", accepted)
    original, _ = apply(
        {},
        [1, "A", "seal panel 1 after noon"],
        [["ADD", "seal", "panel 1", "after noon", "POS"]],
    )
    for text in [
        "I confirm panel 1",
        "I never confirmed panel 1",
        "I support “panel 1”",
        "Confirm panel 10",
    ]:
        print(text, screened(original, [2, "B", text], [["CONFIRM", "r1"]]))


if __name__ == "__main__":
    run()
