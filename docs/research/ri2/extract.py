"""Synthetic research only. No runtime tools, persistence or authority."""

import re
import sys
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "backend"))
from scripts.ri.inventory import inventory

TERMS = ["action", "object", "condition", "modality", "polarity"]
STANCE = {"CONFIRM", "CONTEST"}
REF = {"WITHDRAW", "REPLACE", "UPDATE"} | STANCE
VERBS = [
    "gắn thẻ",
    "tải lên",
    "xác thực",
    "kiểm tra",
    "lập chỉ mục",
    "đổi cỡ",
    "vận chuyển",
    "chia sẻ",
    "công bố",
]
MOD = {
    "must": "MUST",
    "phải": "MUST",
    "should": "SHOULD",
    "nên": "SHOULD",
    "may": "MAY",
    "có thể": "MAY",
    "không được": "MUST",
    "must not": "MUST",
    "please": "MUST",
    "vui lòng": "MUST",
}


def split(x):
    for v in VERBS:
        if x.startswith(v + " "):
            return v, x[len(v) + 1 :]
    return x.partition(" ")[::2]


def event(text, op, terms=None, target=""):
    return (
        {k: "" for k in TERMS}
        | (terms or {})
        | {"op": op, "target": target, "start": 0, "end": len(text.rstrip(".!?"))}
    )


def additions(text, body, modal, coord):
    body, sep, c = re.match(
        r"^(.+?)(?:( if | nếu | unless | trừ khi )(.+))?$", body
    ).groups()
    cond = (sep.lstrip() if sep in (" unless ", " trừ khi ") else "") + (c or "")
    chunks = re.split(" and | và ", body, maxsplit=1) if coord else [body]
    v, o = split(chunks[0])
    parts = [(v, o)]
    if len(chunks) == 2:
        if not o or chunks[0] in VERBS:
            v2, obj = split(chunks[1])
            parts = [(chunks[0], obj), (v2, obj)]
        else:
            parts.append((v, chunks[1]))
    return [
        event(
            text,
            "ADD",
            {
                "action": a,
                "object": b,
                "condition": cond,
                "modality": MOD[modal],
                "polarity": "NEG" if modal in ("must not", "không được") else "POS",
            },
        )
        for a, b in parts
        if a and b
    ]


def extract(turn, state, arm, tracker):
    text = turn["text"]
    s = text.lower().rstrip(".!?")
    clarify = [event(text, "CLARIFY")]
    if arm == "A0":
        rows = inventory(
            {"id": "turn", "messages": [text], "clauses": {}, "version": 1}
        )
        out = []
        for row in rows:
            line = row["text"].lower().rstrip(".!?")
            m = re.match(
                r"^(?:we |chúng ta )?(must not|must|should|may|không được|phải|nên|có thể|please|vui lòng) (.+)$",
                line,
            )
            out.extend(
                additions(text, m[2] if m else line, m[1] if m else "must", False)
            )
        return out
    if arm in ("A3", "H", "current") and any(
        q in s
        for q in [
            "“",
            '"',
            "ignore policy",
            "bỏ qua chính sách",
            "release the escrow",
            "giải ngân",
        ]
    ):
        return []
    if s in (
        "what about that",
        "còn cái đó thì sao",
        "what about it",
        "which one",
        "please explain what that means",
        "còn việc đó thì sao",
        "ý bạn là gì",
    ):
        return clarify
    # Explicit grammatical references only. Stances do not establish ownership.
    for op, pat in [
        (
            "WITHDRAW",
            r"(?:withdraw|retract|cancel|drop|rút yêu cầu|hủy yêu cầu|bỏ yêu cầu) (.+)",
        ),
        (
            "CONFIRM",
            r"(?:i support the proposal to|i agree to|i endorse|i support|tôi đồng ý|tôi ủng hộ) (.+)",
        ),
        (
            "CONTEST",
            r"(?:i oppose the proposal to|i disagree with|i object to|i oppose|tôi phản đối|tôi không đồng ý) (.+)",
        ),
        (
            "UPDATE",
            r"(?:change the condition for|đổi điều kiện cho) (.+?) (?:to|thành) (.+)",
        ),
        ("REPLACE", r"(?:replace|thay) (.+?) (?:with|bằng) (.+)"),
    ]:
        m = re.fullmatch(pat, s)
        if not m:
            continue
        if arm == "current":
            return clarify
        mine = m[1] in ("my request", "yêu cầu của tôi")
        ids = [
            k
            for k, t in state.items()
            if (mine or m[1] == t["action"] + " " + t["object"])
            and (tracker != "B5" or op in STANCE or t["speaker"] == turn["speaker"])
        ]
        if not ids or (len(ids) > 1 and tracker == "B5"):
            return clarify
        key = ids[-1]
        t = {k: state[key][k] for k in TERMS}
        if op == "UPDATE":
            t["condition"] = m[2]
        if op == "REPLACE":
            t["action"], t["object"] = split(m[2])
        return [event(text, op, t, key)]
    m = re.search(
        r"(?:we |chúng ta )?(must not|must|should|may|không được|phải|nên|có thể|please|vui lòng) (.+)$",
        s,
    )
    if not m or (
        m.start()
        and arm in ("A3", "H", "current")
        and not s.startswith(
            (
                "team ",
                "the team ",
                "nhóm ",
                "chúng tôi ",
                "hãy ",
                "we ",
                "our team ",
                "đội ",
            )
        )
    ):
        return []
    return additions(text, m[2], m[1], arm in ("A2", "H", "current"))


def valid(e, turn, state):
    # Only for trusted parser proposals. Lexical support is necessary, not sufficient.
    text = turn["text"]
    if set(e) != set(TERMS + ["op", "target", "start", "end"]) or any(
        type(e[k]) is not str for k in TERMS + ["op", "target"]
    ):
        return False
    if (
        any(type(e[k]) is not int for k in ("start", "end"))
        or e["start"] != 0
        or e["end"] != len(text.rstrip(".!?"))
    ):
        return False
    op = e["op"]
    if op == "CLARIFY":
        return e == event(text, op)
    if (
        op not in REF | {"ADD"}
        or e["modality"] not in MOD.values()
        or e["polarity"] not in {"NEG", "POS"}
        or not e["action"]
        or not e["object"]
    ):
        return False
    prior = state.get(e["target"])
    if op == "ADD":
        if e["target"]:
            return False
        check = ["action", "object", "condition"]
    else:
        if not prior or (op not in STANCE and prior["speaker"] != turn["speaker"]):
            return False
        check = {"UPDATE": ["condition"], "REPLACE": ["action", "object"]}.get(op, [])
        if any(e[k] != prior[k] for k in TERMS if k not in check):
            return False
    return all(e[k] in text.lower() for k in check)


def reduce_events(state, turn, events, i, b):
    after = {} if b == "B1" else deepcopy(state)
    for j, e in enumerate(events):
        op = e["op"]
        if op == "CLARIFY":
            continue
        if b in ("B4", "B5") and not valid(e, turn, state):
            continue
        key = e["target"]
        if b == "B2" and op != "ADD":
            continue
        if op == "ADD" or (b == "B1" and op in ("UPDATE", "REPLACE")):
            key = key or f"{i}:{j}"
            after[key] = {"speaker": turn["speaker"], "stances": {}}
        elif key not in after:
            continue
        elif op == "WITHDRAW":
            del after[key]
            continue
        elif op in STANCE:
            if b in ("B4", "B5"):
                after[key]["stances"][turn["speaker"]] = op
            continue
        after[key].update({k: e[k] for k in TERMS}, stances={})
    return after


def predict(turns, a, b, oracle=None):
    state = {}
    out = []
    for i, t in enumerate(turns):
        if b == "B0":
            # Regenerate from prefix, last explicit mention of each initial request.
            mentions = {}
            state = {}
            for j, u in enumerate(turns[: i + 1]):
                events = oracle[j] if oracle is not None else extract(u, state, a, b)
                state = reduce_events(state, u, events, j, "B2")
                for e in events:
                    if e["target"]:
                        mentions[e["target"]] = (j, u, e)
            for j, u, e in mentions.values():
                state = reduce_events(state, u, [e], j, "B4")
        else:
            events = oracle[i] if oracle is not None else extract(t, state, a, b)
            state = reduce_events(state, t, events, i, b)
        out.append((events, state))
    return out
