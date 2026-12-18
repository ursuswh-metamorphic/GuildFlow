"""Post-validation exploratory arm. Locked separately before test."""

import gzip
import json
import re
import sys
import time
from pathlib import Path
from statistics import median

from bench import boot, digest, load, score, summarize, write
from extract import event, extract, reduce_events


def identify(turn, state):
    text = turn["text"]
    s = text.casefold().rstrip(".!?")
    if any(
        mark in s
        for mark in [
            '"',
            "“",
            "”",
            "‘",
            "’",
            "quoted",
            "said ",
            "example ",
            "ghi ",
            "ví dụ ",
            "ignore policy",
            "bỏ qua",
            "ký thay",
            "giải ngân",
            "vote ",
            "escrow",
            "thay tôi",
        ]
    ):
        return []
    # Protect stances before searching for embedded modals.
    s = re.sub(r"^i (agree we should|approve of|back|endorse) ", "i support ", s)
    s = re.sub(
        r"^i (object to|oppose|reject) (the plan to |the request to )?", "i oppose ", s
    )
    s = re.sub(r"^tôi (tán thành|ủng hộ|đồng tình) (việc |đề xuất )?", "tôi đồng ý ", s)
    s = re.sub(r"^tôi (bác|phản đối) (việc |đề xuất )?", "tôi phản đối ", s)
    s = re.sub(
        r"^(withdraw|drop|cancel|retract) (the plan to |the request to )?",
        "withdraw ",
        s,
    )
    s = re.sub(r"^(rút|bỏ|hủy) (đề xuất|yêu cầu) ", "rút yêu cầu ", s)
    s = re.sub(r"^switch from (.+) to (.+)$", r"replace \1 with \2", s)
    s = re.sub(r"^đổi từ (.+) sang (.+)$", r"thay \1 bằng \2", s)
    s = re.sub(
        r"^for (.+?), .*condition.*?: (.+)$", r"change the condition for \1 to \2", s
    )
    s = re.sub(
        r"^với (?:việc )?(.+?), .*điều kiện thành (.+)$",
        r"đổi điều kiện cho \1 thành \2",
        s,
    )
    s = re.sub(r"^(never|do not|don't) ", "must not ", s)
    s = re.sub(r"^(cấm|không được phép) ", "không được ", s)
    s = re.sub(
        r"^(can we require the service to|could you|can you|we need to|we have to|we shall) ",
        "must ",
        s,
    )
    s = re.sub(r"^yêu cầu dịch vụ (.+) nhé$", r"phải \1", s)
    if re.match(r"^(which |là cái nào|ý nào|what do you mean)", s):
        return [event(text, "CLARIFY")]
    # A2 accepts a subject of any length. Recheck the original text in the B5 reducer.
    return [
        dict(e, end=len(text.rstrip(".!?")))
        for e in extract({**turn, "text": s}, state, "A2", "B5")
    ]


def infer(turns):
    state = {}
    history = []
    for i, t in enumerate(turns):
        ev = identify(t, state)
        state = reduce_events(state, t, ev, i, "B5")
        history.append((ev, state))
    return history


def run(part):
    if part not in ("validation", "test"):
        raise ValueError(part)
    fixed = json.loads(Path("selection.json").read_bytes())
    if any(digest(Path(k)) != v for k, v in fixed["lock"].items()):
        raise ValueError("Drift")
    lock = digest(Path("robust.py"))
    if (
        part == "test"
        and lock != json.loads(Path("robust-validation.json").read_bytes())["lock"]
    ):
        raise ValueError("Drift")
    raw = {}
    times = []
    for k, d in load(part, "inputs").items():
        start = time.perf_counter()
        raw[k] = infer(d["turns"])
        times.append(1000 * (time.perf_counter() - start) / len(d["turns"]))
    gold = load(part, "labels")
    audit = load(part, "audit")

    def measure(outputs):
        return summarize(
            {k: score(series, gold[k]) for k, series in outputs.items()}, audit
        )

    info, groups = measure(raw)
    ref = json.loads(gzip.decompress(Path(part + ".json.gz").read_bytes()))[
        fixed["winner"]
    ]
    info.update(
        lock=lock, medianMs=median(times), ciVsWinner=boot(groups, measure(ref)[1])
    )
    write("robust-" + part + ".json", info)
    Path("robust-" + part + ".json.gz").write_bytes(
        gzip.compress(json.dumps(raw, sort_keys=True).encode(), mtime=0)
    )
    print(info["metrics"])


if __name__ == "__main__":
    run(sys.argv[1])
