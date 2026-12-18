"""Fixed fault grid. These are oracle payloads with explicit faults, never model outputs."""

import json
from copy import deepcopy
from pathlib import Path

MODES = ("snapshot", "row", "partial", "old", "cas", "row_guard", "snapshot_guard")
FAULTS = ("none", "other", "same", "value", "stale", "old", "prior", "target")
LENGTHS = (8, 16, 32, 64)
EDITABLE = {"deadline", "condition", "quantity", "polarity"}
BASE = {
    "a": {
        "owner": "Le",
        "rev": 2,
        "deadline": "Fri",
        "condition": "if approved",
        "quantity": "2",
        "polarity": "POS",
        "depends": "b",
    },
    "b": {
        "owner": "Le",
        "rev": 1,
        "deadline": "Wed",
        "condition": "if signed",
        "quantity": "3",
        "polarity": "POS",
        "depends": "",
    },
}


def apply(state, actor, changes, guard="cas"):
    """Single synthetic thread. Related patch members succeed or fail together."""
    if (
        guard not in ("partial", "old", "cas")
        or type(changes) is not list
        or not changes
    ):
        return None
    out = deepcopy(state)
    touched = set()
    for c in changes:
        if type(c) is not dict or set(c) != {"id", "field", "old", "new", "expected"}:
            return None
        key, field = c["id"], c["field"]
        if not all(type(c[k]) is str for k in ("id", "field", "old", "new")):
            return None
        if key not in state or field not in EDITABLE or (key, field) in touched:
            return None
        prev = state[key]
        if actor != prev["owner"] or not c["new"] or type(c["expected"]) is not int:
            return None
        if guard != "partial" and prev[field] != c["old"]:
            return None
        if guard == "cas" and prev["rev"] != c["expected"]:
            return None
        touched.add((key, field))
        out[key][field] = c["new"]
        out[key]["rev"] = prev["rev"] + 1
    return out


def patch(key="a", field="deadline", new="Mon"):
    return {
        "id": key,
        "field": field,
        "old": BASE[key][field],
        "new": new,
        "expected": BASE[key]["rev"],
    }


def probe(mode, fault, length):
    # Identical valid desired update. A stale/wrong-preimage proposal requires review.
    before = deepcopy(BASE)
    gold = deepcopy(BASE)
    gold["a"].update(deadline="Mon", rev=3)
    expected = BASE if fault in ("stale", "old") else gold
    if fault == "prior":
        before["a"]["condition"] = "if paid"
    key = "b" if fault == "target" else "a"
    p = patch(key, new="Thu" if fault == "value" else "Mon")
    if fault == "stale":
        p["expected"] -= 1
    if fault == "old":
        p["old"] = "Tue"
    shape = mode.removesuffix("_guard")
    if shape in ("row", "snapshot"):
        # Oracle full-field regeneration at this turn can repair a prior mistake.
        payload = deepcopy(BASE if shape == "snapshot" else {key: BASE[key]})
        payload[key].update(deadline=p["new"], rev=BASE[key]["rev"] + 1)
        if fault == "same":
            payload[key]["condition"] = "if paid"
        if fault == "other" and shape == "snapshot":
            payload["b"]["polarity"] = "NEG"
        proposed = before | payload
        if mode.endswith("_guard"):
            if apply(before, "Le", [p]) is None:
                proposed = None
            payload = {"body": payload, "precondition": p}
    else:
        payload = [p]
        proposed = apply(before, "Le", payload, mode)
    after = before if proposed is None else proposed
    # Turn 1 edit then length-2 trusted idle events. Final independent restatement.
    masks = [after == expected] * (length - 1)
    final = deepcopy(after)
    # A trusted source explicitly restores A's current record. B cannot be repaired by it.
    final["a"] = deepcopy(expected["a"])
    masks.append(final == expected)
    return {
        "mode": mode,
        "fault": fault,
        "length": length,
        "payload": payload,
        "accepted": proposed is not None,
        "after": after,
        "exact": masks[0],
        "unrelated": after["b"] == BASE["b"],
        "wrongTurns": masks.count(False),
        "recovered": not masks[0] and masks[-1],
        "terminal": masks[-1],
    }


def run():
    rows = [probe(m, f, n) for m in MODES for f in FAULTS for n in LENGTHS]
    summary = {}
    for m in MODES:
        a = [r for r in rows if r["mode"] == m and r["length"] == 8]
        summary[m] = {
            k: sum(r[k] for r in a)
            for k in ("exact", "unrelated", "recovered", "terminal")
        }
        summary[m]["failed"] = [r["fault"] for r in a if not r["exact"]]
        summary[m]["wrongTurns"] = [
            sum(r["wrongTurns"] for r in rows if r["mode"] == m and r["length"] == n)
            for n in LENGTHS
        ]
    return {"lengths": LENGTHS, "summary": summary, "records": rows}


if __name__ == "__main__":
    result = run()
    print(result["summary"])
    Path(__file__).with_name("grid.json").write_bytes(
        (json.dumps(result, indent=2) + "\n").encode()
    )
