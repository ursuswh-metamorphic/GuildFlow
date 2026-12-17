"""Independent discussion inventory. Source addresses are message-local Unicode intervals."""

import hashlib
import re
from collections import Counter
from itertools import combinations

from scripts.ri.dataset import eligible, encoded
from scripts.ri.retrieval import words
from scripts.ri.scoring import norm

CONDITIONS = {
    "if",
    "when",
    "unless",
    "until",
    "except",
    "only",
    "without",
    "nếu",
    "khi",
    "trừ",
    "chỉ",
    "not",
    "never",
    "không",
}
CONNECT = {"and", "then", "và"}
NEG = {"never", "not", "không"}
HEADS = {
    "add",
    "allow",
    "enable",
    "disable",
    "remove",
    "send",
    "log",
    "show",
    "hide",
    "revoke",
    "encrypt",
    "delete",
    "print",
    "publish",
    "validate",
    "scan",
    "archive",
    "cancel",
    "grant",
    "edit",
    "record",
    "restore",
    "save",
    "thuê",
    "hoàn",
    "ghi",
    "tóm",
    "tự",
    "restart",
    "infer",
    "expose",
}
EXCLUDE = ("excluded ", "loại trừ ")
BAN = ("do not ", "không được ")


def polarity(text):
    v = norm(text)
    for prefix in EXCLUDE + BAN:
        if v.startswith(prefix):
            return ("excluded" if prefix in EXCLUDE else "ban"), v.removeprefix(prefix)
    for suffix in (" is excluded", " are excluded"):
        if v.endswith(suffix):
            return "excluded", v.removesuffix(suffix)
    return "statement", v


def record(c, m, pieces, relation="independent"):
    msg = c["messages"][m]
    spans = [[m, i, j] for i, j in pieces]
    text = " ".join(msg[i:j] for i, j in pieces)
    t = words(text)
    at = next((i for i, v in enumerate(t) if v in CONDITIONS), len(t))
    head = next((i for i, v in enumerate(t) if v in HEADS), 0) if t[0] in {"let", "allow"} else 0
    key = hashlib.sha256(encoded([c["id"], spans]).encode()).hexdigest()[:12]
    return dict(
        id=key,
        parent=c["id"],
        spans=spans,
        text=text,
        predicate=t[head],
        target=t[head + 1 : at],
        actor=t[1:head] or None,
        negated=bool(set(t) & NEG),
        modifiers=t[at:],
        relation=relation,
        accepted=False,
        authority=False,
    )


def inventory(c, signed=True, guard=True):
    # A reset currently drops all prior turns, including potentially unrelated requests.
    msgs = c["messages"]
    active = []
    for m, msg in enumerate(msgs):
        raw = list(re.finditer(r"[\w-]+", msg))
        if not raw:
            continue
        first = raw[0].group().casefold()
        if first in {"actually", "instead", "correction", "no", "final", "change"} and m:
            active = []
        if "“" in msg and "”" in msg and m < len(msgs) - 1:
            continue
        if first in {"also", "actually", "correction", "no"}:
            raw = raw[1:]
        if raw and raw[-1].group().casefold() == "instead":
            raw = raw[:-1]
        if raw:
            active.append((m, raw))
    terms = [polarity(v)[1] for v in eligible(c).values()] if signed else []
    actions = []
    for m, ts in active:
        t = [x.group().casefold() for x in ts]

        def span(i, j, seq=ts):
            return seq[i].start(), seq[j - 1].end()

        pivots = [i for i, x in enumerate(t) if x in CONNECT and 0 < i < len(t) - 1]
        if len(pivots) != 1 or (guard and set(t[: pivots[0]]) & CONDITIONS):
            actions.append(record(c, m, [span(0, len(t))]))
            continue
        i = pivots[0]
        left, right = t[:i], t[i + 1 :]
        a, b = [span(0, i)], [span(i + 1, len(t))]
        if i == 1 and len(right) > 1 and " ".join([left[0], *right[1:]]) in terms:
            a.append(span(i + 2, len(t)))
        elif " ".join([left[0], *right]) in terms and " ".join(right) not in terms:
            b.insert(0, span(0, 1))
        elif not (t[i] == "then" or right[0] in HEADS or " ".join(right) in terms):
            actions.append(record(c, m, [span(0, len(t))]))
            continue
        actions.extend(
            [record(c, m, a), record(c, m, b, "after" if t[i] == "then" else "independent")]
        )
    return actions


def coverage(c, candidates, reference):
    """Forward grounding and reverse inventory accountability, independent of gold."""
    checks = set()
    requests = Counter(norm(a["text"]) for a in reference)
    observed = Counter()
    for x in candidates:
        spans = x["spans"]
        if not spans or any(
            not (0 <= m < len(c["messages"]) and 0 <= i < j <= len(c["messages"][m]))
            for m, i, j in spans
        ):
            checks.add("invalid")
            continue
        source = " ".join(c["messages"][m][i:j] for m, i, j in spans)
        if any((a[0], a[2]) > (b[0], b[1]) for a, b in zip(spans, spans[1:], strict=False)):
            checks.add("invalid")
        q = norm(x["text"])
        if q != norm(source):
            checks.add("unbound")
        if not q or q not in requests:
            checks.add("extra")
        observed[q] += 1
    if any(v > 1 for v in observed.values()):
        checks.add("repeat")
    if requests - observed:
        checks.add("missing")
    for item in candidates:
        if sum(set(k.split()).issubset(words(item["text"])) for k in requests) > 1:
            checks.add("merge")
    return sorted(checks)


def adapt(c, proposals, evidence=True):
    """RL1 local structural adaptation. Links and approval stay distinct."""
    retained = {}
    for x in proposals:
        retained.setdefault(x["text"].strip().lower(), x)
    assessed = {}
    for k, x in retained.items():
        signals = coverage(c, [x], [x])
        assessed[k] = "insufficient" if signals else "linked"
    promoted = [x for k, x in retained.items() if not evidence or assessed[k] == "linked"]
    types = {x["id"]: "constraint" if x["modifiers"] else "functional" for x in promoted}
    ambiguity = [
        x["id"]
        for x in promoted
        if set(words(x["text"])) & {"it", "them", "that", "other", "đó", "nó", "kia"}
    ]
    pairs = list(combinations(promoted, 2))
    if len(promoted) > 20:
        pairs = pairs[:50]
    deps = [[b["id"], a["id"]] for a, b in pairs if b["relation"] == "after"]
    conflicts = [
        [a["id"], b["id"]]
        for a, b in pairs
        if set(words(a["text"])) - NEG - {"do"} == set(words(b["text"])) - NEG - {"do"}
        and a["negated"] != b["negated"]
    ]
    links = {x["id"]: x["spans"] for x in promoted}
    questions = [["clarify", i] for i in ambiguity] + [["resolve", p] for p in conflicts]
    questions.extend(["locate-source", k] for k, v in assessed.items() if v == "insufficient")
    return dict(
        assessed=assessed,
        types=types,
        ambiguity=ambiguity,
        dependencies=deps,
        conflicts=conflicts,
        links=links,
        questions=questions,
        draft=[x["text"] for x in promoted],
        accepted=[],
        authority=False,
    )
