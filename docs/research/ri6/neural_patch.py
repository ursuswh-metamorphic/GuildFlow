"""Predict an inert schema using learned heads. Structural span binding only."""

import re
from copy import deepcopy
from datetime import date

import torch
from torch import nn

from tracker import PASSIVE, reduce_one


# Fixture identifiers and ISO slots are syntax. No speech acts are recognized here.
def spans(text):
    ids = list(re.finditer(r"\b[A-Z]\b", text))
    dates = list(re.finditer(r"\b[0-9]{4}-[0-9]{2}-[0-9]{2}\b", text))
    return ids, dates


def template(text, events, order, votes, cancelled):
    """Label encoding on training trajectories only. Prefer explicit occurrence."""
    ids, dates = spans(text)

    def pointer(k):
        if not k:
            return ""
        for i, m in enumerate(ids):
            if m[0] == k:
                return f"id{i}"
        if k == cancelled:
            return "cancelled"
        if k in votes:
            return "position"
        if order and k == order[0]:
            return "opening"
        return "unbound"

    result = []
    for op, k, v in events:
        field = next((f"d{i}" for i, m in enumerate(dates) if m[0] == v), None)
        result.append((op, pointer(k), field or pointer(v)))
    return tuple(result)


def exemplars(streams):
    bank = []
    for s, lang, ts in streams:
        if s != "dev":
            continue
        state = {}
        cancelled = None
        for a, text, es in ts:
            votes = {k for k, r in state.items() if r["votes"].get(a) == "CONFIRM"}
            bank.append((a, text, template(text, es, list(state), votes, cancelled)))
            for e in es:
                if not reduce_one(state, a, e):
                    raise ValueError("training event")
                if e[0] == "CANCEL":
                    cancelled = e[1]
    return bank


def head(x, labels, q):
    """Two-layer supervised probe, fixed regularization and epoch budget."""
    torch.manual_seed(314)
    classes = sorted(set(labels))
    y = torch.tensor([classes.index(z) for z in labels])
    net = nn.Sequential(
        nn.Linear(x.shape[1], 96), nn.GELU(), nn.Linear(96, len(classes))
    )
    opt = torch.optim.AdamW(net.parameters(), lr=0.008)
    for _ in range(60):
        loss = nn.functional.cross_entropy(net(torch.tensor(x)), y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    with torch.no_grad():
        prob = net(torch.tensor(q)).softmax(1)
    return [(classes[i], float(p)) for p, i in zip(*prob.max(1), strict=True)]


def plans(x, y, q):
    similarities = q @ x.T
    nearest = similarities.argmax(1)
    codes = [tuple(zip(*row, strict=True)) for row in y]
    joint = head(x, y, q)
    ops = head(x, [c[0] for c in codes], q)
    refs = head(x, [c[1] for c in codes], q)
    vals = head(x, [c[2] for c in codes], q)
    output = []
    for i, n in enumerate(nearest):
        p = min(ops[i][1], refs[i][1], vals[i][1])
        fields = (ops[i][0], refs[i][0], vals[i][0])
        fact = (
            tuple(zip(*fields, strict=True)) if len(set(map(len, fields))) == 1 else ()
        )
        matches = [j for j, c in enumerate(codes) if c[0] == ops[i][0]]
        routed = max(matches, key=lambda j: similarities[i, j])
        output.append(
            {
                "retrieved": (y[n], float(similarities[i, n])),
                "joint": joint[i],
                "operation_first": (y[routed], ops[i][1]),
                "factorized": (fact, p),
                "agreement": (fact if fact == joint[i][0] else (), p),
                "selective": (
                    joint[i][0]
                    if joint[i][1] >= 0.8
                    else (fact if fact == joint[i][0] else ()),
                    joint[i][1],
                ),
            }
        )
    return output


class Memory:
    def __init__(self):
        self.state = {}
        self.cancelled = None

    def apply(self, actor, text, code):
        ids, dates = spans(text)
        explicit = {f"id{i}": m[0] for i, m in enumerate(ids)}
        values = {f"d{i}": m[0] for i, m in enumerate(dates)}
        positions = [
            k for k, r in self.state.items() if r["votes"].get(actor) == "CONFIRM"
        ]
        pointers = {
            **explicit,
            "": "",
            "opening": next(iter(self.state), None),
            "cancelled": self.cancelled,
            "position": positions[0] if len(positions) == 1 else None,
        }
        result = []
        draft = deepcopy(self.state)
        for op, target, value in code:
            k = pointers.get(target)
            v = values.get(value, pointers.get(value))
            if k is None or v is None:
                return []
            if op in ("ADD", "UPDATE"):
                try:
                    date.fromisoformat(v)
                except ValueError:
                    return []
            elif op != "DEPEND" and v:
                return []
            if op not in PASSIVE and not k:
                return []
            event = [op, k, v]
            if not reduce_one(draft, actor, event):
                return []
            result.append(event)
        if result:
            self.state = draft
            for op, k, _ in result:
                if op == "CANCEL":
                    self.cancelled = k
        return result
