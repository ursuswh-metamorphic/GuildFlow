"""Causal CPU comparators. No model, credentials, labels or product state."""

import json
import re
from collections import defaultdict
from copy import deepcopy

from extract import predict

EDITS = {"ADD", "UPDATE", "CANCEL", "RESTORE", "DEPEND"}
POINTER = {"ADD": "@first", "CANCEL": "@cancel", "CONFIRM": "@yes", "REJECT": "@no"}
MODES = ("B0", "B1", "B2", "B3", "B4", "B5", "B6")
PASSIVE = ("CLARIFY", "NOOP")


def reduce_one(state, actor, event):
    op, k, v = event
    if op in PASSIVE:
        return not k and not v
    if op in EDITS and actor != "Ari":
        return False
    if op == "ADD":
        if k in state or not k or not v:
            return False
        state[k] = {"due": v, "rev": 1, "active": True, "dep": "", "votes": {}}
        return True
    if k not in state:
        return False
    item = state[k]
    if item["active"] == (op == "RESTORE"):
        return False
    if op in EDITS:
        if op == "DEPEND":
            seen = {k}
            parent = v
            while parent:
                if parent in seen or parent not in state:
                    return False
                seen.add(parent)
                parent = state[parent]["dep"]
            if not v:
                return False
            item["dep"] = v
        elif op == "UPDATE":
            if not v:
                return False
            item["due"] = v
        else:
            item["active"] = op == "RESTORE"
        item["votes"].clear()
        item["rev"] += 1
    elif op in ("CONFIRM", "REJECT"):
        item["votes"][actor] = op
    elif op == "WITHDRAW" and actor in item["votes"]:
        del item["votes"][actor]
    else:
        return False
    return True


def veto(text, events):
    # Independent negative screen only. It cannot infer positive support.
    return any(e[0] not in PASSIVE for e in events) and bool(
        re.search(
            r"[“‘\x22]|\b(?:spam|reported|never|not yet|maybe|if|chưa|nếu|tự động|which|không rõ)\b",
            text,
            re.IGNORECASE,
        )
    )


class Tracker:
    def __init__(self, mode):
        self.mode = mode
        self.state = {}
        self.log = []
        self.edges = defaultdict(list)
        self.anchors = {}
        self.size = 0
        self.checks = 0

    def resolve(self, actor, ref):
        mode = self.mode
        index = (ref, "" if ref == "@first" else actor)
        if mode == "B2":
            ids = [
                k
                for k, v in self.state.items()
                if (ref == "@cancel" and not v["active"])
                or (
                    ref in ("@yes", "@no")
                    and v["votes"].get(actor)
                    == ("CONFIRM" if ref == "@yes" else "REJECT")
                )
            ]
            self.measure(self.state)
            return ids[0] if len(ids) == 1 else ""
        if mode == "B6":
            pointer = self.anchors.get(index, "")
            self.measure(pointer)
            return pointer
        if mode in ("B4", "B5"):
            rows = [self.log[t][2][i] for t, i in self.edges.get(index, [])]
            self.measure(rows)
        else:
            records = self.log[-4:] if mode == "B1" else self.log
            rows = [
                e
                for a, _, events in records
                if ref == "@first" or actor == a
                for e in events
                if POINTER.get(e[0]) == ref
            ]
            if mode == "B3":
                rows = rows[-4:]
                self.measure(rows)
            else:
                self.measure(records)
        return rows[0 if ref == "@first" else -1][1] if rows else ""

    def measure(self, value):
        self.size += len(
            json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()
        )

    def step(self, actor, text, oracle=None, first_only=False):
        events = deepcopy(oracle) if oracle is not None else predict(actor, text)
        if first_only:
            events = events[:1]
        for e in events:
            if e[1].startswith("@"):
                e[1] = self.resolve(actor, e[1])
        checked = self.mode == "B5" or (
            self.mode == "B6"
            and any(e[0] in ("CONFIRM", "REJECT", "UPDATE", "ADD") for e in events)
        )
        self.checks += int(checked)
        draft = deepcopy(self.state)
        held = (checked and veto(text, events)) or not all(
            reduce_one(draft, actor, e) for e in events
        )
        if held:
            events = []
        else:
            self.state = draft
        for i, (op, k, _) in enumerate(events):
            ref = POINTER.get(op)
            if not ref:
                continue
            idx = (ref, "" if ref == "@first" else actor)
            if self.mode in ("B4", "B5"):
                self.edges[idx].append((len(self.log), i))
            if self.mode == "B6" and (ref != "@first" or idx not in self.anchors):
                self.anchors[idx] = k
        if self.mode not in ("B2", "B6"):
            self.log.append((actor, text, events))
        return events, held
