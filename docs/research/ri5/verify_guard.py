"""Research-only eligibility for advice. Never applies a mutation."""

from dataclasses import dataclass

from harness import key


@dataclass(frozen=True)
class Reading:
    context: str
    fields: tuple[str, ...]


def bind(context, fields):
    return Reading(key(context), tuple(fields))


def complete(history):
    return bool(history) and all(
        isinstance(entry, list)
        and len(entry) == 2
        and type(entry[0]) is int
        and entry[0] == i
        and isinstance(entry[1], str)
        and entry[1].strip()
        for i, entry in enumerate(history, 1)
    )


def candidate(context, event):
    op, k, due = event
    target = context["histories"].get(k)
    base = target[1][-1][:] if target and target[1] else None
    return {
        "context": key(context),
        "actor": context["current"][0],
        "event": [op, k, due],
        "base": base,
    }


def eligible(context, proposal, reading):
    if not isinstance(reading, Reading) or reading.context != key(context):
        return False
    interpretation = reading.fields
    if set(proposal) != {"context", "actor", "event", "base"} or proposal[
        "context"
    ] != key(context):
        return False
    actor, text = context["current"]
    if (
        actor != proposal["actor"]
        or not isinstance(interpretation, tuple)
        or len(interpretation) != 4
        or not all(isinstance(v, str) for v in interpretation)
    ):
        return False
    op, k, due, quote = interpretation
    if [op, k, due] != proposal["event"] or not quote.strip() or quote not in text:
        return False
    if op in ("HOLD", "NOOP", "CLARIFY"):
        return not k and not due and proposal["base"] is None
    if k not in context["histories"]:
        return False
    _, chain = context["histories"][k]
    if (
        not complete(chain)
        or proposal["base"] != chain[-1]
        or type(proposal["base"][0]) is not int
    ):
        return False
    if op == "UPDATE":
        return (
            actor == "Ari"
            and bool(due.strip())
            and due in quote
            and due != chain[-1][1]
        )
    return op in ("CONFIRM", "REJECT") and not due
