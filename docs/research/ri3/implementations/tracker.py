"""RI-3 candidate-only state. Inputs are ordinary JSON data, never tool calls."""

import re
from copy import deepcopy

FIELDS = {"action", "object", "condition", "modality", "polarity", "logic"}
EDIT = {"UPDATE", "REPLACE", "WITHDRAW"}
STANCE = {"CONFIRM", "CONTEST"}
IDLE = {"CLARIFY", "NOOP"}
MODES = {"selective", "span", "reset"}


def _plain(s, limit=1024, empty=False):
    return (
        type(s) is str
        and len(s) <= limit
        and (empty or bool(s))
        and s == s.strip()
        and s.isprintable()
    )


def _shape(item):
    return (
        type(item) is dict
        and item.keys() == FIELDS
        and all(_plain(v, empty=k == "condition") for k, v in item.items())
        and item["modality"] in {"MUST", "SHOULD", "MAY"}
        and item["polarity"] in {"POS", "NEG"}
        and item["logic"] in {"SINGLE", "AND", "OR", "BUNDLE"}
        and all(item[k] == item[k].lower() for k in ("action", "object", "condition"))
    )


def _grounded(item, text, prior):
    # Literal support is an ablation, not semantic entailment.
    for key in ("action", "object", "condition"):
        value = item[key]
        if not value or value == prior.get(key):
            continue
        if not re.search(r"(?<!\w)" + re.escape(value) + r"(?!\w)", text.lower()):
            return False
    return True


def valid(state, turn, i, event, mode="selective"):
    """Check one proposal against a trusted, single-dialogue state."""
    if (
        type(mode) is not str
        or mode not in MODES
        or type(i) is not int
        or not 0 <= i < 10**9
        or type(turn) is not dict
        or not _plain(turn.get("speaker"), 128)
        or type(turn.get("text")) is not str
        or not 0 < len(turn["text"]) <= 32768
        or not turn["text"].strip()
        or type(event) is not dict
        or event.keys() != {"op", "target", "items"}
    ):
        return False
    op, target, items = event["op"], event["target"], event["items"]
    if type(op) is not str or type(target) is not str or type(items) is not list:
        return False
    prior = {}
    if op in IDLE:
        return not target and not items
    if op == "ADD":
        if (
            target
            or len(items) not in (1, 2)
            or any(f"{i}:{j}" in state for j in (0, 1))
        ):
            return False
    elif op in EDIT | STANCE:
        if (
            not re.fullmatch(r"(0|[1-9][0-9]{0,8}):[01]", target)
            or int(target[:-2]) >= i
        ):
            return False
        if target not in state:
            return False
        prior = state[target]
        if op in EDIT and prior["speaker"] != turn["speaker"]:
            return False
        if op in STANCE or op == "WITHDRAW":
            return not items
        if len(items) != 1:
            return False
    else:
        return False
    if not all(_shape(it) for it in items):
        return False
    if op == "ADD":
        if any((it["logic"] == "AND") != (len(items) == 2) for it in items):
            return False
        if len(items) == 2 and items[0] == items[1]:
            return False
    elif items[0]["logic"] == "AND" and prior["logic"] != "AND":
        return False
    return mode == "span" or all(
        _grounded(it, turn["text"], prior if op == "UPDATE" else {}) for it in items
    )


def step(state, turn, i, event, mode="selective"):
    """Return an independent snapshot. Invalid events never partially apply."""
    if not valid(state, turn, i, event, mode):
        return deepcopy(state)
    after = {} if mode == "reset" else deepcopy(state)
    op, key = event["op"], event["target"]
    speaker = turn["speaker"]
    if op == "ADD":
        for j, item in enumerate(event["items"]):
            after[f"{i}:{j}"] = {**item, "speaker": speaker, "stances": {}}
    elif op == "WITHDRAW":
        after.pop(key, None)
    elif op in STANCE:
        after[key] = deepcopy(state[key])
        after[key]["stances"][speaker] = op
    elif op in {"UPDATE", "REPLACE"}:
        after[key] = {**event["items"][0], "speaker": speaker, "stances": {}}
    return after


class ScopedReplay:
    """Offline harness. Caller binds trusted project/thread and orders turns."""

    def __init__(self, project, thread):
        if not _plain(project, 128) or not _plain(thread, 128):
            raise ValueError("Invalid trusted scope")
        self.scope = (project, thread)
        self.state = {}
        self.index = 0

    def apply(self, project, thread, i, turn, event):
        if (project, thread) != self.scope or type(i) is not int or i != self.index:
            return False
        if not valid(self.state, turn, i, event):
            return False
        self.state = step(self.state, turn, i, event)
        self.index += 1
        return True
