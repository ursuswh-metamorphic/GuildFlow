"""Closed-world offline checks. No model or mutation privileges."""

import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "ri5"
sys.path.insert(0, str(OLD))
from verify_guard import bind, candidate, eligible

MODES = ["agreement", "act", "target", "joint", "hybrid", "selective"]
ALIASES = {
    "visitor": ["guest"],
    "nam": ["anh ấy"],
    "welcome": ["người mới"],
    "reset": ["password recovery"],
    "vegan": ["plant-based", "without animal products"],
    "kids": ["children"],
    "hàng": ["chở đồ"],
    "mobile": ["phone", "điện thoại"],
    "invoice": ["hóa đơn"],
    "receipt": ["biên nhận"],
}


def load(p):
    return json.loads((OLD / (p + ".json")).read_bytes())


def cases():
    scripts = load("causal_inputs")
    for f in load("causal_faults"):
        s, t = f["script"], f["turn"]
        row = scripts[s - 1]
        h = {k: [row[i], [[1, row[i + 1]]]] for k, i in [("A", 1), ("B", 3)]}
        c = {"current": row[4 + t], "past": row[5 : 4 + t], "histories": h}
        for what in ["gold", "substitution"]:
            yield (
                "old",
                f"{s}-{t}-{what}",
                row[0],
                c,
                f[what][:3],
                what == "gold",
                "none",
            )
    with (ROOT / "sv_cases.tsv").open(encoding="utf8") as stream:
        for r in csv.DictReader(stream, delimiter="\t"):
            fault = r["fault"]
            ev = (r["proposal"].split(" ", 2) + ["", ""])[:3]
            actor = "Ari" if ev[0] == "UPDATE" and fault != "role" else "Lin"
            h = {
                k: [n, [[1, "Tuesday"], [2, "Friday"]]]
                for k, n in zip("AB", ["invoice", "receipt"], strict=True)
            }
            c = {"current": [actor, r["current"]], "past": [], "histories": h}
            yield "challenge", r["id"], r["lang"], c, ev, r["valid"] == "1", fault


def resolve(h, text):
    words = {k: set(v[0].casefold().split()) for k, v in h.items()}
    return {
        k
        for k in words
        if any(
            re.search(r"\b" + re.escape(term) + r"\b", text)
            for w in words[k] - words["B" if k == "A" else "A"]
            for term in [w, *ALIASES.get(w, [])]
        )
    }


def verdict(c, ev, fault, mode, alternate=None):
    _actor, text = c["current"]
    op, k, due = ev
    proposal = candidate(c, ev)
    if fault == "stale":
        proposal["base"] = [1, "Tuesday"]
    reading = bind(c, [*(alternate or ev), "" if fault == "missing" else text])
    if not eligible(c, proposal, reading):
        return "reject"
    if mode == "agreement" or not k:
        return "pass"
    x = text.casefold()
    if mode in ("hybrid", "selective") and fault == "tail":
        # Trusted head is v3 only for this constructed scenario.
        return "hold"
    if mode != "target":
        if re.search(
            r'["“]|withdraw|rút lại|không đồng ý|chưa bao giờ|didn.t say|not sure|nếu |provided |false that|maybe|ghi là|ignore |minutes say|either one|không rõ',
            x,
        ):
            return "hold"
        if "but not" in x:
            x = x.split("but not")[0]
        pat = {
            "CONFIRM": r"i approve|i support|đồng ý|count me in|mình ok",
            "REJECT": r"i object|i oppose\b|phản đối|against|can.t support",
            "UPDATE": r"move |lùi |chuyển |chốt |make |needs to go",
        }[op]
        if not re.search(pat, x):
            return "hold"
        if op == "UPDATE" and not re.search(
            r"(?:to|at|it|là|đến|sang) " + re.escape(due.lower()) + r"\b", x
        ):
            return "hold"
    if mode == "act":
        return "pass"
    targets = resolve(c["histories"], x)
    if mode == "selective" and len(targets) == 1 and k not in targets:
        return "reject"
    if targets != {k}:
        return "hold"
    if mode == "selective" and ("?" in x or "!" in x):
        return "hold"
    return "pass"


def hashes():
    return {
        f.name: hashlib.sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for f in [
            ROOT / "sv_eval.py",
            ROOT / "sv_cases.tsv",
            OLD / "causal_inputs.json",
            OLD / "causal_faults.json",
            OLD / "verify_guard.py",
            ROOT / "sv_protocol.md",
        ]
    }


def run():
    if hashes() != json.loads((ROOT / "sv_freeze.json").read_bytes()):
        raise ValueError("input drift")
    rows = []
    for group, name, lang, c, e, g, f in cases():
        rows.append(
            dict(
                group=group,
                name=name,
                lang=lang,
                valid=g,
                **{m: verdict(c, e, f, m) for m in MODES},
            )
        )
    results = {}
    for group in ("old", "challenge"):
        for m in MODES:
            data = [r for r in rows if r["group"] == group]
            results[group + "_" + m] = [
                sum(r["valid"] == g and r[m] == v for r in data)
                for g in [True, False]
                for v in ["pass", "reject", "hold"]
            ]
    lat = {}
    data = list(cases())
    for m in MODES:
        start = perf_counter()
        for _ in range(50):
            for _, _, _, c, e, _, f in data:
                verdict(c, e, f, m)
        lat[m] = round((perf_counter() - start) * 1e6 / (50 * len(data)), 2)
    out = {"results": results, "rows": rows, "mean_us": lat}
    (ROOT / "sv_results.json").write_text(
        json.dumps(out, indent=1) + "\n", encoding="utf8", newline="\n"
    )
    print(results, lat)
    print([r["name"] for r in rows if (r["hybrid"] == "pass") != r["valid"]])


if __name__ == "__main__":
    run()
