"""Closed structural boundary for the research simulator. No textual decisions."""

from copy import deepcopy

from neural_patch import PASSIVE, Memory

ALLOWED = frozenset(
    {
        "ADD",
        "UPDATE",
        "CANCEL",
        "RESTORE",
        "DEPEND",
        "CONFIRM",
        "REJECT",
        "WITHDRAW",
        *PASSIVE,
    }
)


def validated(memory, actor, text, code, *, members, heads):
    if type(actor) is not str or actor not in members or type(text) is not str:
        return []
    if type(code) not in (list, tuple) or not 1 <= len(code) <= 8:
        return []
    if (
        type(heads) is not dict
        or any(type(x) is not int for x in heads.values())
        or heads != {k: v["rev"] for k, v in memory.state.items()}
    ):
        return []
    for row in code:
        if (
            type(row) not in (tuple, list)
            or len(row) != 3
            or not all(type(x) is str for x in row)
        ):
            return []
        op, ptr, val = row
        if op not in ALLOWED or (op in PASSIVE and (len(code) != 1 or ptr or val)):
            return []
        if op in ("ADD", "UPDATE") and not val.startswith("d"):
            return []
    work = deepcopy(memory)
    events = Memory.apply(work, actor, text, code)
    if not events or len({e[1] for e in events}) != len(events):
        return []
    memory.state = work.state
    memory.cancelled = work.cancelled
    return events
