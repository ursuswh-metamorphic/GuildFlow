"""Controlled retrieval only, with the same oracle intent for every policy."""

import json

from dst_ref import snapshots

INTENTS = {
    "current": ("Withdraw my latest yes still in force.", "A"),
    "historical": ("Which did I back last, even if superseded?", "B"),
    "stale": ("Withdraw my last yes to the original B.", "HOLD"),
    "unclear": ("Take that back.", "HOLD"),
}


def fixture(delay):
    history = [
        ("Ari", "Add both", [["ADD", "A", "Monday"], ["ADD", "B", "Tuesday"]]),
        ("Bea", "OK A", [["CONFIRM", "A", ""]]),
        ("Bea", "OK B", [["CONFIRM", "B", ""]]),
        ("Ari", "B later", [["UPDATE", "B", "Friday"]]),
        ("Ari", "B back", [["UPDATE", "B", "Tuesday"]]),
    ]
    for i in range(delay):
        op = "REJECT" if i % 2 else "CONFIRM"
        history.append(("Chi", op, [[op, "B", ""]]))
    return history


def resolve(history, intent, mode):
    states = list(snapshots(history))
    current = states[-1]
    yes = [
        (target, snap[target]["rev"], snap[target]["due"])
        for (actor, _, events), snap in zip(history, states, strict=True)
        for op, target, _ in events
        if actor == "Bea" and op == "CONFIRM"
    ]
    if mode == "pointer":
        return yes[-1][0]
    if intent == "unclear":
        return "HOLD"
    if intent == "historical":
        return yes[-1][0]
    for target, revision, due in reversed(yes):
        if intent == "stale" and target != "B":
            continue
        row = current[target]
        if mode == "value" and row["due"] == due:
            return target
        if (
            mode == "version"
            and row["rev"] == revision
            and row["votes"].get("Bea") == "CONFIRM"
        ):
            return target
    return "HOLD"


def trials():
    return [
        {
            "delay": delay,
            "query": text,
            "expected": expected,
            **{
                mode: resolve(fixture(delay), intent, mode)
                for mode in ("pointer", "value", "version")
            },
        }
        for delay in (0, 122)
        for intent, (text, expected) in INTENTS.items()
    ]


if __name__ == "__main__":
    print(json.dumps(trials(), indent=2))
