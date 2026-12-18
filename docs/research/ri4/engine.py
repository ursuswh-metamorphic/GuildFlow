"""One advisory request per message. Run from Colab after the pinned RI3 setup."""

import json
import re
import time
from pathlib import Path

import compact as c
import model as m
from tracker import step, valid

ARMS = ["B1", "B0", "B2", "B3", "C0", "C2", "R1", "H1", "H2", "H3", "H4", "H5"]
NAMED = {"C0", "C2"}
PATCH = {"C2", "B2", "B3", "H2", "H3", "H4", "H5"}
GRAPH = {"H1", "H2", "H3", "H4", "H5"}
BASE = """\nOutput exactly one array. Copy LIVE keys literally. Use no articles before objects. Treat deadlines (including preposition) and exceptions as conditions. A question requesting work is ADD. For a change in amount, modality or deadline use UPDATE, not REPLACE. Preserve AND on editing one conjunct. A different duty is REPLACE. CONFIRM and CONTEST concern a proposal. Never infer consent from silence."""
DECOMP = """\nBefore emitting, silently enumerate both duties and distribute shared objects and qualifiers. Never split conditions, alternatives or inseparable bundles. Verify the count matches requested actions."""
SPARSE = """\nUPDATE exception: ONLY emit [3,"ID",{"condition":"by noon"}] or another nonempty object containing changed fields only. Keys action, object, condition, modality, polarity, logic. Never regenerate untouched fields. Clear condition with an empty string."""


def spec(mode):
    if mode in ("B1", "R1"):
        return c.SPEC
    s = c.SPEC + BASE
    if mode in PATCH:
        s = s.replace("complete revised item", "object of changed fields") + SPARSE
    if mode in ("H3", "H5"):
        s += DECOMP
    if mode in NAMED:
        s = s.replace("FIRST number", "FIRST string")
        for i, key in enumerate(c.CODES):
            s = s.replace(f"{i} = ", f"{key} = ").replace(f"[{i}", f'["{key}"')
    return s


def rank(q, edges, graph):
    words = m.lexical(q["LAST"]["text"])
    prev = q["earlier"]
    scores = [len(words & m.lexical(t["text"])) for t in prev]
    if graph:
        # Live item -> originating turn and latest accepted revision, never future relations.
        for key, value in q["LIVE"].items():
            anchor = int(key.split(":")[0])
            similarity = len(words & m.lexical(value["object"] + " " + value["action"]))
            weight = similarity + int(value["speaker"] == q["LAST"]["speaker"])
            scores[anchor] += weight
            if key in edges:
                scores[edges[key]] += weight
    return sorted(
        sorted(range(len(prev)), key=lambda i: (scores[i], i), reverse=True)[:2]
    )


def make(d, i, mode):
    q = c.query(d, i, "compact")
    if mode not in ("B1", "R1"):
        ex = (
            {"condition": "by monday"}
            if mode in PATCH
            else ["ship", "posters", "by monday", "MUST", "POS", "SINGLE"]
        )
        q["examples"] += [
            [
                "Move it to by Monday. (own LIVE 1:0 ship posters by Sunday)",
                [3, "1:0", ex],
            ],
            ["I disagree with posters (LIVE 1:0 ship posters)", [7, "1:0"]],
        ]
    if mode in NAMED:
        q["examples"] = [
            [text, [c.CODES[seq[0]], *seq[1:]]] for text, seq in q["examples"]
        ]
    if mode in GRAPH or mode == "B3":
        indices = rank(q, d["edges"], mode in GRAPH)
        q["earlier"] = [dict(index=j, **q["earlier"][j]) for j in indices]
    return q


def decode(raw, state, mode):
    if mode in NAMED:
        try:
            seq = json.loads(raw, object_pairs_hook=unique)
            if type(seq) != list or not seq or seq[0] not in c.CODES:
                return {}
            raw = m.encode([c.CODES.index(seq[0]), *seq[1:]])
        except (ValueError, RecursionError):
            return {}
    if mode in PATCH:
        try:
            x = json.loads(raw, object_pairs_hook=unique)
        except (ValueError, RecursionError):
            return {}
        if isinstance(x, list) and x and x[0] == 3:
            if (
                len(x) != 3
                or type(x[0]) != int
                or type(x[1]) != str
                or x[1] not in state
                or not isinstance(x[2], dict)
                or not x[2]
                or set(x[2]) - set(c.KEYS)
            ):
                return {}
            prior = state[x[1]]
            if not all(type(v) == str for v in x[2].values()):
                return {}
            raw = m.encode([3, x[1], [x[2].get(k, prior[k]) for k in c.KEYS]])
    return c.parse(raw)


def unique(seq):
    if len(seq) != len(dict(seq)):
        raise ValueError
    return dict(seq)


def review(e, t, live):
    text = t["text"].lower()
    if not e or not e["items"]:
        return True
    prior = live.get(e["target"], {})
    if (
        e["op"] == "UPDATE"
        and prior.get("condition")
        and not e["items"][0]["condition"]
        and not re.search(r"remove|drop|unconditional|bỏ|không cần", text)
    ):
        return False
    return not (
        re.search(r"\b(must not|do not|never|không được|cấm)\b", text)
        and any(x["polarity"] != "NEG" for x in e["items"])
    )


def locate(live, turn, mode):
    """Only target an item if the score has a unique winner."""
    if not live:
        return None
    if mode == "recent":
        return next(reversed(live))
    pool = {k: v for k, v in live.items() if v["speaker"] == turn["speaker"]}
    if len(pool) == 1:
        return next(iter(pool))
    if mode == "owner" or not pool:
        return None
    words = set(re.findall(r"\w+", turn["text"].lower()))

    # Inflection heuristic. An exact match and a stem hit receive the same weight.
    def rank(v):
        return sum(
            any(w == a or (len(a) >= 4 and w.startswith(a)) for w in words)
            for a in re.findall(r"\w+", v["action"] + " " + v["object"])
        )

    scores = {k: rank(v) for k, v in pool.items()}
    best = max(scores.values())
    winners = [k for k, n in scores.items() if n == best]
    return winners[0] if len(winners) == 1 else None


def propose(live, t, mode):
    key = locate(live, t, mode)
    if key is None:
        return {}
    row = {k: live[key][k] for k in sorted(c.KEYS)}
    text = t["text"].lower().rstrip(".!?")
    qualifier = re.search(
        r"\b(?:after|before|by|unless|if|trước|sau khi|nếu|trừ khi) .+$", text
    )
    if qualifier:
        row["condition"] = qualifier[0]
    elif re.search("remove exception|drop exception|bỏ .*ngoại lệ", text):
        row["condition"] = ""
    if re.search(r"\b(should|advisory|nên)\b", text):
        row["modality"] = "SHOULD"
    elif re.search(r"\b(may|optional|tùy chọn)\b", text):
        row["modality"] = "MAY"
    number = re.search(r"\b\d+\b", text)
    if number and not qualifier:
        row["object"] = re.sub(r"\b\d+\b", number[0], row["object"], count=1)
    if all(v == live[key][k] for k, v in row.items()):
        return {}
    return {"target": key, "op": "UPDATE", "items": [row]}


def route(event, state, turn, index, mode):
    if mode == "R1":
        patch = propose(state, turn, "owner_action")
        if valid(state, turn, index, patch):
            return patch
    return event


def run(part, mode):
    import torch

    assert mode in ARMS
    dest = Path(f"{part}-{mode}.json")
    if dest.exists():
        raise FileExistsError
    docs = json.loads(Path(f"{part}.json").read_bytes())
    for d in docs:
        d.update(state={}, edges={}, trace=[])
    torch.cuda.reset_peak_memory_stats()
    start = time.perf_counter()
    for i in range(max(len(d["turns"]) for d in docs)):
        batch = [d for d in docs if i < len(d["turns"])]
        queries = [make(d, i, mode) for d in batch]
        logs = m.generate([(spec(mode), q) for q in queries], 240, "[")
        for d, r, q in zip(batch, logs, queries, strict=True):
            t = d["turns"][i]
            e = route(decode(r["raw"], d["state"], mode), d["state"], t, i, mode)
            rejected = mode in ("H4", "H5") and not review(e, t, d["state"])
            if rejected:
                e = {}
            ok = valid(d["state"], t, i, e)
            if ok and e["op"] in ("UPDATE", "REPLACE"):
                d["edges"][e["target"]] = i
            d["state"] = step(d["state"], t, i, e)
            d["trace"].append(
                {"event": e, "calls": [r], "valid": ok, "rejected": rejected}
            )
        print(part, mode, i, round(time.perf_counter() - start, 1), flush=True)
    result = {
        "part": part,
        "mode": mode,
        "config": m.CONFIG,
        "env": m.env,
        "seconds": time.perf_counter() - start,
        "peak": torch.cuda.max_memory_allocated(),
        "rows": {str(i): d["trace"] for i, d in enumerate(docs)},
    }
    with dest.open("x") as out:
        json.dump(result, out, ensure_ascii=False)
